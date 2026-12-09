require('./suite').run('json_parse').catch(e => { console.error(e); process.exitCode=1; });
