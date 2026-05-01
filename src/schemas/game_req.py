from marshmallow import Schema, fields, validate

class MoveRequest(Schema):
    position = fields.Int(required=True, validate=validate.Range(min=1, max=9))
