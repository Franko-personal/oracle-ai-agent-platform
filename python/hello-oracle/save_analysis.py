from pathlib import Path
import os

import oracledb

WALLET_DIR = str(Path.home() / ".oracle" / "agentfactorydb")

with oracledb.connect(
        user="logapp",
        password=os.environ["DB_PASSWORD"],
        dsn="agentfactorydb_tp",
        config_dir=WALLET_DIR,
        wallet_location=WALLET_DIR,
        wallet_password=os.environ["WALLET_PASSWORD"],
) as connection:
    with connection.cursor() as cursor:
        source_name = "python-test.log"
        total_lines = 500
        error_count = 12
        cursor.execute(
            "INSERT INTO ANALYSES (source_name, total_lines, error_count) VALUES (:source_name,:total_lines,:error_count) ",
            {"source_name": source_name, "total_lines": total_lines, "error_count": error_count}
        )
    connection.commit()
