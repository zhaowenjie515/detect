from pathlib import Path
from peewee import SqliteDatabase

db = SqliteDatabase(str(Path(r"db\database.db")))

# 手动迁移脚本
with db.atomic():
    db.execute_sql(
        """
        ALTER TABLE products 
        ADD COLUMN match_thres NUMERIC NOT NULL DEFAULT 0.7
    """
    )
    db.execute_sql(
        """
        ALTER TABLE products 
        ADD COLUMN anomalib_enable INTEGER NOT NULL DEFAULT 1
    """
    )
