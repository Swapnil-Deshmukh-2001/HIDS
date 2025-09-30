from marshmallow import(
    Schema,
    fields,
)

class suspicious_log(Schema):
    id = fields.Int(dump_only=True)
    log = fields.Str(allow_none=True)
    type = fields.Str(allow_none=True)
    msg = fields.Str(allow_none=True)
    creation_date_time = fields.DateTime()
