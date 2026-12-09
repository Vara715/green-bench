const fs = require('fs');
const path = require('path');
const os = require('os');
const crypto = require('crypto');

function parseArgs() {
    const args = process.argv.slice(2);
    let fileSizeMb = 15;
    let concurrency = 1;
    let optimization = 'Default';

    for (let i = 0; i < args.length; i++) {
        if (args[i] === '--file-size-mb' && args[i + 1]) fileSizeMb = parseInt(args[i + 1]);
        if (args[i] === '--concurrency' && args[i + 1]) concurrency = parseInt(args[i + 1]);
        if (args[i] === '--optimization' && args[i + 1]) optimization = args[i + 1];
    }
    return { fileSizeMb, concurrency, optimization };
}

function main() {
    const { fileSizeMb } = parseArgs();
    const blockSize = 64 * 1024; // 64 KB
    const numBlocks = Math.floor((fileSizeMb * 1024 * 1024) / blockSize);

    const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'greenbench_node_io_'));
    const srcFile = path.join(tmpDir, 'benchmark_src.bin');
    const dstFile = path.join(tmpDir, 'benchmark_dst.bin');

    let bytesWritten = 0;
    let bytesRead = 0;

    try {
        const pattern = Buffer.from("GREENBENCH_ENERGY_BENCHMARK_PAYLOAD_DATA_BLOCK_0123456789ABCDEF");
        const blockBuf = Buffer.alloc(blockSize);
        for (let i = 0; i < blockSize; i++) {
            blockBuf[i] = pattern[i % pattern.length];
        }

        const fdSrc = fs.openSync(srcFile, 'w');
        for (let i = 0; i < numBlocks; i++) {
            fs.writeSync(fdSrc, blockBuf);
            bytesWritten += blockSize;
        }
        fs.fsyncSync(fdSrc);
        fs.closeSync(fdSrc);

        const hasher = crypto.createHash('sha256');
        const readBuf = Buffer.alloc(blockSize);
        const fdIn = fs.openSync(srcFile, 'r');
        const fdOut = fs.openSync(dstFile, 'w');

        let bytes = 0;
        while ((bytes = fs.readSync(fdIn, readBuf, 0, blockSize, null)) > 0) {
            bytesRead += bytes;
            const slice = readBuf.subarray(0, bytes);
            hasher.update(slice);
            for (let i = 0; i < Math.min(256, bytes); i++) {
                slice[i] = ~slice[i] & 0xFF;
            }
            fs.writeSync(fdOut, slice);
            bytesWritten += bytes;
        }
        fs.fsyncSync(fdOut);
        fs.closeSync(fdIn);
        fs.closeSync(fdOut);

        const digest = hasher.digest('hex');
        const totalIo = bytesWritten + bytesRead;

        const result = {
            status: "success",
            workload: "File Processing",
            operations: numBlocks * 2,
            bytes_processed: totalIo,
            checksum: digest.substring(0, 16)
        };
        console.log(JSON.stringify(result));
    } finally {
        try {
            if (fs.existsSync(srcFile)) fs.unlinkSync(srcFile);
            if (fs.existsSync(dstFile)) fs.unlinkSync(dstFile);
            if (fs.existsSync(tmpDir)) fs.rmdirSync(tmpDir);
        } catch (e) {}
    }
}

main();
