const crypto = require('crypto');

function parseArgs() {
    const args = process.argv.slice(2);
    let totalBlocks = 40000;
    let blockSize = 1024;
    let concurrency = 1;
    let optimization = 'Default';

    for (let i = 0; i < args.length; i++) {
        if (args[i] === '--total-blocks' && args[i + 1]) totalBlocks = parseInt(args[i + 1]);
        if (args[i] === '--block-size' && args[i + 1]) blockSize = parseInt(args[i + 1]);
        if (args[i] === '--concurrency' && args[i + 1]) concurrency = parseInt(args[i + 1]);
        if (args[i] === '--optimization' && args[i + 1]) optimization = args[i + 1];
    }
    return { totalBlocks, blockSize, concurrency, optimization };
}

function main() {
    const { totalBlocks, blockSize } = parseArgs();

    const seedPrefix = Buffer.from('greenbench-benchmark-block-seed-0-');
    const payload = Buffer.alloc(blockSize);
    seedPrefix.copy(payload);
    for (let i = seedPrefix.length; i < blockSize; i++) {
        payload[i] = 120; // 'x'
    }

    const hasher = crypto.createHash('sha256');
    const intBuf = Buffer.alloc(4);

    for (let i = 0; i < totalBlocks; i++) {
        hasher.update(payload);
        intBuf.writeUInt32LE(i, 0);
        hasher.update(intBuf);
    }

    const digest = hasher.digest('hex');
    const totalBytes = totalBlocks * (blockSize + 4);

    const result = {
        status: "success",
        workload: "Cryptographic Hashing",
        operations: totalBlocks,
        bytes_processed: totalBytes,
        algorithm: "SHA-256",
        digest_sample: digest.substring(0, 16)
    };
    console.log(JSON.stringify(result));
}

main();
