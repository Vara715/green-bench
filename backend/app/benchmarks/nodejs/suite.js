const fs = require('node:fs');
const { Worker, isMainThread, workerData, parentPort } = require('node:worker_threads');
const { createHash } = require('node:crypto');
const digest = b => createHash('sha256').update(b).digest('hex');
const units = {matrix_mult:'output cells', sorting:'integers', json_parse:'documents', hash_bench:'blocks', file_proc:'files'};

function partition({key, n, start, end, shared}) {
  const data = Buffer.from(shared);
  if (key === 'matrix_mult') {
    const part = Buffer.alloc(4 * (end-start) * n);
    for (let i=start; i<end; i++) for (let j=0; j<n; j++) {
      let value=0;
      for (let k=0; k<n; k++) value += data[i*n+k] * data[n*n+k*n+j];
      part.writeUInt32LE(value, 4*((i-start)*n+j));
    }
    return part;
  }
  if (key === 'sorting') return Buffer.from(data.subarray(start,end)).sort();
  if (key === 'json_parse') return Buffer.concat(data.toString().split('\n').slice(start,end).map(s=>Buffer.from(JSON.parse(s))));
  const parts=[];
  for(let i=start;i<end;i++) {
    const block=data.subarray(i*256,(i+1)*256);
    if(key==='hash_bench') parts.push(Buffer.from(digest(block)));
    else {
      const path='file-'+i;
      fs.writeFileSync(path,block);
      fs.writeFileSync(path,fs.readFileSync(path).map(x=>x^0x5a));
      parts.push(fs.readFileSync(path));
      fs.unlinkSync(path);
    }
  }
  return Buffer.concat(parts);
}

function merge(a,b) {
  const out = Buffer.alloc(a.length+b.length);
  let i=0,j=0;
  for(let k=0;k<out.length;k++) out[k]=(j===b.length || (i<a.length && a[i]<=b[j])) ? a[i++] : b[j++];
  return out;
}

async function run(key) {
  const [workers,n,seed]=process.argv.slice(2).map(Number);
  const data=fs.readFileSync('input.bin');
  const shared=new SharedArrayBuffer(data.length);
  Buffer.from(shared).set(data);
  const parts=await Promise.all(Array.from({length:workers},(_,i)=>new Promise((resolve,reject)=>{
    const thread = new Worker(__filename,{workerData:{key,n,start:Math.floor(i*n/workers),end:Math.floor((i+1)*n/workers),shared}});
    thread.once('message',v=>resolve(Buffer.from(v)));
    thread.once('error',reject);
    thread.once('exit',code=>{if(code) reject(new Error('Worker failed'));});
  })));
  const output=key==='sorting'?parts.reduce(merge):Buffer.concat(parts);
  console.log(JSON.stringify({workload:key,input_identifier:digest(data),input_size:n,seed,requested_workers:workers,
    effective_workers:parts.length,completed_work_units:key==='matrix_mult'?n*n:n,work_unit_type:units[key],
    bytes_processed:data.length,output_checksum:digest(output),status:'success'}));
}
if (!isMainThread) parentPort.postMessage(partition(workerData));
module.exports={run};
