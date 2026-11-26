#!/usr/bin/env python3
"""Small regression checks for link parsing, moves and read-only generation."""
import importlib.util
import runpy
import tempfile
from pathlib import Path
from unittest.mock import patch
import sys
from check_docs_links import links, check, anchors, oversized, LINE_LIMITS

def test():
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory)
        (root/'a.md').write_text('# A\n# A\n## 条目 `item`\n<a id="alias"></a>\n')
        (root/'index.md').write_text('[a](a.md#a-1) [b](a.md#条目-item) [c](a.md#alias)\n```\n[x](missing.md)\n```\n![x](pic.svg)\n')
        (root/'pic.svg').write_text('<svg/>')
        result=check(root)
        assert not result['missing'] and not result['missing_fragments'], result
        (root/'index.md').write_text('[a](a.md#absent) [b](absent.md)')
        result=check(root)
        assert len(result['missing'])==len(result['missing_fragments'])==1
        (root/'.tmp').mkdir();(root/'.tmp'/'skip.md').write_text('[x](bad.md)')
        assert check(root)['pages']==2
        (root/'index.md').write_text('[ref]: a.md\n<img src="pic.svg">\n`[ignore](bad.md)`')
        assert not check(root)['missing']
        page=root/'development/agents/project-team.md';page.parent.mkdir(parents=True)
        page.write_text('x\n'*LINE_LIMITS['development/agents/project-team.md'])
        assert not oversized(root)
        page.write_text('x\n'*(LINE_LIMITS['development/agents/project-team.md']+1))
        assert oversized(root)
    status=runpy.run_path(str(Path.home()/'research-harness/tools/status.py'))
    f=status['project_links']
    assert f('[a](local.md#x) [b](../T9/map.md)','maps/T2/map.md')=='[a](maps/T2/local.md#x) [b](maps/T9/map.md)'
    assert f('[x](https://example.org) [y](#id)','maps/T2/map.md')=='[x](https://example.org) [y](#id)'
    path=Path(__file__).with_name('update_data_pipeline_md.py')
    spec=importlib.util.spec_from_file_location('pipeline',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory);output=root/'report.md'
        module.RESOURCE=root/'missing-resource.json';module.PARALLEL=root/'missing-parallel.json';module.PMC=root/'missing-pmc';module.PUBCHEM_V10=root/'missing-candidate'
        with patch.object(sys,'argv',[str(path),'--output',str(output)]):module.main()
        text=output.read_text()
        assert '未知' in text and '回执读取错误' in text and '当前 L1–L4 进度' in text
        assert 'v1 只构建' not in text and '0 完整通过' not in text
        assert list(root.iterdir())==[output]
    print('docs maintenance regression checks passed')
if __name__=='__main__':test()
