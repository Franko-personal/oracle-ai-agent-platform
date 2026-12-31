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
        min_error = 0
        cursor.execute("SELECT id,source_name,total_lines,error_count from analyses where error_count >= :min_error ORDER BY created_at DESC",
                       {"min_error": min_error})
        data = cursor.fetchall()
        for id, source_name, total_lines, error_count in data:
            print(f"#{id} {source_name} : {error_count} errors in {total_lines} lines")
