from odoo import models, fields


class MaterialSupplier(models.Model):
    _name = 'material.supplier'
    _description = 'Material Supplier'

    name = fields.Char(
        string='Supplier Name',
        required=True
    )

    active = fields.Boolean(
        default=True
    )