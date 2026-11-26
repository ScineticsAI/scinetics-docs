import fcntl, os, glob
d='/tmp/cluster-resource-executor-%d'%os.getuid(); busy=0; n=0
for f in glob.glob(d+'/cpu-*.lock'):
    n+=1; fh=open(f,'a+')
    try: fcntl.flock(fh, fcntl.LOCK_EX|fcntl.LOCK_NB); fcntl.flock(fh, fcntl.LOCK_UN)
    except OSError: busy+=1
    fh.close()
print(n,'locks, busy',busy)
