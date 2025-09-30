from sqlalchemy.orm import Session

from models import suspicious_log
# from models import Models
# from sqlalchemy import(
#     Date,
#     datetime
# )
# pyright: reportUnusedFunction=false

def _insert_into_suspicious_log( 
    session: Session,
    log: str,
    type: str,
    msg: str,
    creation_date_time: str,
):
    log_entry = suspicious_log(
        log=log,
        type=type,
        msg=msg,
        creation_date_time=creation_date_time
    )

    session.add(log_entry)
    session.commit()