"""Read immutable published SFT batches without tokenization or index.jsonl scans."""
from bisect import bisect_right
import json
import mmap
import operator
from pathlib import Path
import struct


class BinarySFTDataset:
    """Map-style rows in declared manifest order; only the active batch is mapped."""

    def __init__(self, manifests, *, vocab_size, max_length, preserve_declared_paths=False):
        if not manifests or max_length <= 0:
            raise ValueError('binary SFT requires manifests and a positive max_length')
        self.max_length = max_length
        self.vocab_size = vocab_size
        self.batches, self.ends = [], []
        self.stats = dict(rows=0, tokens=0, supervised_tokens=0)
        self._active, self._maps = None, []
        for name in manifests:
            path = Path(name)
            path = (path if path.is_absolute() else Path.cwd()/path) if preserve_declared_paths else path.resolve()
            meta = json.loads(path.read_text())
            status = meta.get('status')
            published = status in ('PUBLISHED_CANDIDATE', 'L4_PARTIAL_PUBLISHED_TEXT_ONLY', 'published')
            if not published and not (status is None and meta.get('schema') == 'sft-l4-u32-i32-v1'):
                raise ValueError(f'unsupported/unpublished binary batch: {path}')
            tokenizer = meta.get('tokenizer', {})
            declared_vocab = meta.get('vocab_size', tokenizer.get('vocab_size') if isinstance(tokenizer, dict) else None)
            if declared_vocab != vocab_size:
                raise ValueError(f'binary batch vocabulary differs from model: {path}')
            if meta.get('template', meta.get('chat_template')) != 'qwen3_5_nothink':
                raise ValueError(f'unsupported binary SFT template: {path}')
            files = meta.get('files', {})
            names = set(files) if isinstance(files, dict) else {f['path'] for f in files}
            ids = meta.get('input_ids') or ('input_ids.u32' if 'input_ids.u32' in names else 'tokens.u32')
            paths = [path.parent / p for p in (ids, meta.get('labels', 'labels.i32'), meta.get('offsets', 'offsets.u64'))]
            rows = int(meta.get('rows', meta.get('records', 0)))
            tokens = int(meta.get('tokens', meta.get('input_tokens', 0)))
            if rows <= 0 or tokens <= 0:
                raise ValueError(f'empty binary batch: {path}')
            self.batches.append((path, paths, rows, tokens))
            self.stats['rows'] += rows
            self.stats['tokens'] += tokens
            self.stats['supervised_tokens'] += int(meta['supervised_tokens'])
            self.ends.append(self.stats['rows'])

    def __len__(self):
        return self.stats['rows']

    def close(self):
        for mapping in self._maps:
            mapping.close()
        self._active, self._maps = None, []

    def __getstate__(self):
        # Spawn workers reopen mappings; never pickle token storage.
        return {**self.__dict__, '_active': None, '_maps': []}

    def __getitem__(self, index):
        index = operator.index(index)
        if index < 0:
            index += len(self)
        if not 0 <= index < len(self):
            raise IndexError(index)
        batch = bisect_right(self.ends, index)
        row = index - (self.ends[batch - 1] if batch else 0)
        manifest, paths, rows, tokens = self.batches[batch]
        if batch != self._active:
            self.close()
            try:
                for path, size in zip(paths, (tokens * 4, tokens * 4, (rows + 1) * 8)):
                    with path.open('rb') as stream:
                        mapping = mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)
                    self._maps.append(mapping)
                    if len(mapping) != size:
                        raise ValueError(f'binary storage size differs from manifest: {path}')
                self._active = batch
            except BaseException:
                self.close()
                raise
        ids, labels, offsets = self._maps
        start, end = struct.unpack_from('<QQ', offsets, row * 8)
        if not 0 <= start < end <= tokens:
            raise ValueError(f'invalid offsets: {manifest}, row {row}')
        length = end - start
        if length > self.max_length:
            raise ValueError(f'SFT row exceeds cutoff_len (no truncation): {manifest}, row {row}, length {length} > {self.max_length}')
        result = {'input_ids': list(struct.unpack_from(f'<{length}I', ids, start * 4)),
                'labels': list(struct.unpack_from(f'<{length}i', labels, start * 4)),
                'attention_mask': [1] * length}
        if getattr(self, 'track_indices', False):
            result['_row_index'] = index
        return result


def model_vocab_size(checkpoint, expected=None):
    config = json.loads((Path(checkpoint) / 'config.json').read_text())
    size = config.get('text_config', config)['vocab_size']
    if expected is not None and size != expected:
        raise ValueError(f'model vocabulary {size} differs from configured {expected}')
    return size


def validate_recipe(recipe):
    required = dict(stage='sft', template='qwen3_5_nothink', packing=False,
                    train_on_prompt=False, mask_history=True, enable_thinking=False)
    for key, value in required.items():
        if recipe.get(key) != value:
            raise ValueError(f'binary SFT requires {key}={value}')
    if recipe.get('ignore_pad_token_for_loss', True) is not True:
        raise ValueError('binary SFT padding labels must remain -100')
    if recipe.get('do_eval') or recipe.get('do_predict'):
        raise ValueError('binary SFT snapshot is training-only')
    if recipe.get('group_by_length'):
        raise ValueError('binary SFT does not support full-dataset length scans')
    if recipe.get('include_effective_tokens_per_second'):
        raise ValueError('binary SFT does not support full-dataset TPS scans')
    if recipe.get('neat_packing'):
        raise ValueError('binary SFT supports unpacked runs only')
    if recipe.get('resume_from_checkpoint'):
        checkpoint = Path(recipe['resume_from_checkpoint'])
        if checkpoint.parent != Path(recipe.get('output_dir', '')) or not (checkpoint/'trainer_state.json').is_file():
            raise ValueError('binary resume requires a native checkpoint in the same output directory')
    if recipe.get('finetuning_type') not in ('full', 'lora'):
        raise ValueError('binary SFT supports full or lora finetuning')


def snapshot_manifests(path, *, expected_vocab=264472):
    """Freeze membership and order from DATA's supplied path list, never glob."""
    path = Path(path)
    snapshot = json.loads(path.read_text())
    if snapshot.get('schema') != 'sft-candidate-l4-path-snapshot-v1':
        raise ValueError('unsupported SFT candidate snapshot')
    if snapshot.get('purpose') not in (None, 'sft_train_candidates'):
        raise ValueError('snapshot must contain SFT training candidates')
    contract = snapshot['tokenizer_contract']
    if (contract['vocab_size'], contract['chat_eos_id'], contract['labels_ignore_index']) != (expected_vocab, 248046, -100):
        raise ValueError('SFT candidate contract mismatch')
    return [str(path.parent / name) for lane in snapshot['lanes'] for name in lane['batch_manifest_paths']]
