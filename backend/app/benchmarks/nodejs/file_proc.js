require('./suite').run('file_proc').catch(e => { console.error(e); process.exitCode=1; });
