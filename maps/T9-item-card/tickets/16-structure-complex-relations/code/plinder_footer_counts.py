"""Row counts of the PLINDER shared copy (parquet footers only) per top-level dir and per index file. Output plinder-footer-counts.csv"""
import pyarrow.parquet as pq, glob, os, csv
R="/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09"
w=csv.writer(open("plinder-footer-counts.csv","w")); w.writerow(["path","files","rows","bytes"])
tot=0
for d in sorted(os.listdir(R)):
    fs=sorted(glob.glob(f"{R}/{d}/**/*.parquet",recursive=True))
    n=sum(pq.ParquetFile(f).metadata.num_rows for f in fs); b=sum(os.path.getsize(f) for f in fs); tot+=n
    w.writerow([d,len(fs),n,b])
    if d=="index":
        for f in fs: w.writerow(["index/"+os.path.basename(f),1,pq.ParquetFile(f).metadata.num_rows,os.path.getsize(f)])
w.writerow(["TOTAL","",tot,""])
