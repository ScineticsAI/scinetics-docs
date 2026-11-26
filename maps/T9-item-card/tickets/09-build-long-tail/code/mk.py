import json,sys
n,script=sys.argv[1:3]; args=sys.argv[3:]
cores=int(__import__('os').environ.get('CORES','16')); mem=int(__import__('os').environ.get('MEM','64')); node=__import__('os').environ.get('NODE','node-7')
d=json.load(open('run/zinc_a_task.json')); d['name']=n; d['argv']=d['argv'][:2]+[script]+args; d['workers']=1; d['shardable']=False; d.pop('honors_shard_env',None); d['authorized_nodes']=[node]; d['max_cpu_cores']=cores; d['memory_gib']=mem; d['estimated_output_gib']=1
json.dump(d,open(f'run/{n}.json','w'))
