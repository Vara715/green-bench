require('./suite').run('matrix_mult').catch(e => { console.error(e); process.exitCode=1; });
