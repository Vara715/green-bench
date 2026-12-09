require('./suite').run('hash_bench').catch(e => { console.error(e); process.exitCode=1; });
