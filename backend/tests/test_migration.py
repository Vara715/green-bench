import os
import sqlite3
import subprocess
import sys


def test_mvp_migration(tmp_path):
    dbfile = tmp_path / "mvp.db"
    with sqlite3.connect(dbfile) as con:
        con.executescript("""
        CREATE TABLE experiments (id INTEGER PRIMARY KEY, workload TEXT, language TEXT, deployment TEXT, optimization TEXT,
            concurrency INTEGER, repetitions INTEGER, status TEXT, system_info_snapshot TEXT, stage TEXT, completed_runs INTEGER,error_message TEXT,created_at DATETIME);
        CREATE TABLE benchmark_runs (id INTEGER PRIMARY KEY,experiment_id INTEGER,run_number INTEGER,execution_time_ms FLOAT NOT NULL,
            energy_joules FLOAT,energy_available BOOLEAN,data_source TEXT,cpu_percent FLOAT NOT NULL,memory_mb FLOAT NOT NULL,
            throughput FLOAT NOT NULL,status TEXT,error_message TEXT,created_at DATETIME);
        INSERT INTO experiments(id,workload,language) VALUES (1,'Sorting','Python');
        INSERT INTO benchmark_runs(id,experiment_id,execution_time_ms,cpu_percent,memory_mb,throughput) VALUES(1,1,10,5,3,2);
        """)
    env = dict(
        os.environ, GREENBENCH_DATA=str(tmp_path), DATABASE_URL=f"sqlite:///{dbfile}"
    )
    for _ in range(2):
        subprocess.run(
            [
                sys.executable,
                "-c",
                "from app.database.migrate import migrate; migrate()",
            ],
            env=env,
            check=True,
        )
    assert len(list(tmp_path.glob("*.bak"))) == 1
    with sqlite3.connect(dbfile) as con:
        assert con.execute(
            "select execution_time_ms,research from benchmark_runs"
        ).fetchone() == (10, None)
        assert con.execute("select version_num from alembic_version").fetchone() == (
            "research_2",
        )
