const { Worker, isMainThread, parentPort, workerData } = require('worker_threads');

function parseArgs() {
    const args = process.argv.slice(2);
    let size = 300;
    let concurrency = 1;
    let optimization = 'Default';

    for (let i = 0; i < args.length; i++) {
        if (args[i] === '--size' && args[i + 1]) size = parseInt(args[i + 1]);
        if (args[i] === '--concurrency' && args[i + 1]) concurrency = parseInt(args[i + 1]);
        if (args[i] === '--optimization' && args[i + 1]) optimization = args[i + 1];
    }
    return { size, concurrency, optimization };
}

function generateMatrix(n, offset) {
    const mat = [];
    for (let i = 0; i < n; i++) {
        const row = new Float64Array(n);
        for (let j = 0; j < n; j++) {
            row[j] = ((i * j + offset) % 100) / 10.0;
        }
        mat.push(row);
    }
    return mat;
}

function runSequential(n) {
    const A = generateMatrix(n, 1);
    const B = generateMatrix(n, 2);
    const C = [];
    for (let i = 0; i < n; i++) {
        C.push(new Float64Array(n));
    }

    for (let i = 0; i < n; i++) {
        const aRow = A[i];
        const cRow = C[i];
        for (let k = 0; k < n; k++) {
            const aik = aRow[k];
            const bRow = B[k];
            for (let j = 0; j < n; j++) {
                cRow[j] += aik * bRow[j];
            }
        }
    }

    let checksum = 0;
    for (let i = 0; i < n; i++) {
        checksum += C[i][i];
    }
    return checksum;
}

async function main() {
    const { size, concurrency } = parseArgs();
    const checksum = runSequential(size);
    const ops = 2 * (size ** 3);

    const result = {
        status: "success",
        workload: "Matrix Multiplication",
        operations: ops,
        size: size,
        checksum: parseFloat(checksum.toFixed(4))
    };
    console.log(JSON.stringify(result));
}

main();
