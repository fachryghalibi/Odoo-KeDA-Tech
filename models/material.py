from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Material(models.Model):
    _name = 'material.material'
    _description = 'Material'

    material_code = fields.Char(
        string='Material Code',
        required=True
    )

    material_name = fields.Char(
        string='Material Name',
        required=True
    )

    material_type = fields.Selection(
        selection=[
            ('fabric', 'Fabric'),
            ('jeans', 'Jeans'),
            ('cotton', 'Cotton'),
        ],
        string='Material Type',
        required=True
    )

    buy_price = fields.Float(
    string='Material Buy Price',
    required=True,
    digits=(16, 2)
    )

    supplier_id = fields.Many2one(
        comodel_name='material.supplier',
        string='Related Supplier',
        required=True,
        ondelete='restrict'
    )

    _sql_constraints = [
        (
            'material_code_unique',
            'UNIQUE(material_code)',
            'Material Code must be unique.'
        ),
    ]

    @api.constrains('buy_price')
    def _check_buy_price(self):
        for record in self:
            if record.buy_price < 100:
                raise ValidationError(
                    'Material Buy Price must be greater than or equal to 100.'
                )