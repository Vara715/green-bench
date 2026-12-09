require('./suite').run('sorting').catch(e => { console.error(e); process.exitCode=1; });
