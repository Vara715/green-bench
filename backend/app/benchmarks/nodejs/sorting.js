function parseArgs() {
    const args = process.argv.slice(2);
    let count = 1000000;
    let concurrency = 1;
    let optimization = 'Default';

    for (let i = 0; i < args.length; i++) {
        if (args[i] === '--count' && args[i + 1]) count = parseInt(args[i + 1]);
        if (args[i] === '--concurrency' && args[i + 1]) concurrency = parseInt(args[i + 1]);
        if (args[i] === '--optimization' && args[i + 1]) optimization = args[i + 1];
    }
    return { count, concurrency, optimization };
}

function generateData(count) {
    const arr = new Uint32Array(count);
    let state = 42;
    const a = 1664525;
    const c = 1013904223;
    const m = 4294967296; // 2^32

    for (let i = 0; i < count; i++) {
        state = (Math.imul(a, state) + c) >>> 0;
        arr[i] = state;
    }
    return arr;
}

function main() {
    const { count } = parseArgs();
    const data = generateData(count);

    data.sort();

    let checksum = 0;
    for (let i = 0; i < 1000; i++) {
        checksum = (checksum + data[i]) % 1000000000;
    }

    const result = {
        status: "success",
        workload: "Sorting",
        operations: count,
        checksum: checksum
    };
    console.log(JSON.stringify(result));
}

main();
