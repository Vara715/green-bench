function parseArgs() {
    const args = process.argv.slice(2);
    let records = 5000;
    let iterations = 15;
    let concurrency = 1;
    let optimization = 'Default';

    for (let i = 0; i < args.length; i++) {
        if (args[i] === '--records' && args[i + 1]) records = parseInt(args[i + 1]);
        if (args[i] === '--iterations' && args[i + 1]) iterations = parseInt(args[i + 1]);
        if (args[i] === '--concurrency' && args[i + 1]) concurrency = parseInt(args[i + 1]);
        if (args[i] === '--optimization' && args[i + 1]) optimization = args[i + 1];
    }
    return { records, iterations, concurrency, optimization };
}

function generateSampleDataset(numRecords) {
    const list = [];
    for (let i = 0; i < numRecords; i++) {
        list.push({
            id: i,
            uuid: `usr-${i.toString(16).padStart(6, '0')}-greenbench`,
            metric: {
                cpu_load: (i * 17) % 100,
                memory_mb: 128 + (i * 31) % 1024,
                temperature_c: 45.5 + (i % 30),
                tags: [`env-${i % 5}`, `cluster-${i % 3}`, "production"]
            },
            history: [
                { timestamp: 1700000000 + 0, value: ((i + 0) * 7) % 50 },
                { timestamp: 1700000000 + 60, value: ((i + 1) * 7) % 50 },
                { timestamp: 1700000000 + 120, value: ((i + 2) * 7) % 50 },
                { timestamp: 1700000000 + 180, value: ((i + 3) * 7) % 50 },
                { timestamp: 1700000000 + 240, value: ((i + 4) * 7) % 50 }
            ],
            active: (i % 2 === 0)
        });
    }
    return list;
}

function main() {
    const { records, iterations } = parseArgs();
    const dataset = generateSampleDataset(records);
    const jsonStr = JSON.stringify(dataset);
    const rawBytes = Buffer.byteLength(jsonStr, 'utf8');

    for (let i = 0; i < iterations; i++) {
        const parsed = JSON.parse(jsonStr);
        const reserialized = JSON.stringify(parsed);
    }

    const totalOps = records * iterations;
    const totalBytes = rawBytes * iterations * 2;

    const result = {
        status: "success",
        workload: "JSON Parsing",
        operations: totalOps,
        bytes_processed: totalBytes,
        records: records,
        iterations: iterations
    };
    console.log(JSON.stringify(result));
}

main();
