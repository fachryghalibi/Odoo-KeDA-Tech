# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
from odoo.exceptions import ValidationError
import json


class MaterialAPI(http.Controller):

    def _json_response(self, data, status=200):
        response = request.make_response(
            json.dumps(data),
            headers=[('Content-Type', 'application/json')]
        )
        response.status_code = status
        return response

    def _material_to_dict(self, material):
        return {
            'id': material.id,
            'material_code': material.material_code,
            'material_name': material.material_name,
            'material_type': material.material_type,
            'buy_price': material.buy_price,
            'supplier': {
                'id': material.supplier_id.id,
                'name': material.supplier_id.name,
            }
        }

    def _get_json_data(self):
        try:
            return json.loads(
                request.httprequest.data.decode('utf-8')
            )
        except (ValueError, TypeError):
            return None

    @http.route(
        '/api/materials',
        type='http',
        auth='user',
        methods=['GET'],
        csrf=False
    )
    def get_materials(self, **kwargs):
        materials = request.env['material.material'].search([])

        data = [
            self._material_to_dict(material)
            for material in materials
        ]

        return self._json_response({
            'success': True,
            'data': data
        })

    @http.route(
        '/api/materials/<int:material_id>',
        type='http',
        auth='user',
        methods=['GET'],
        csrf=False
    )
    def get_material(self, material_id, **kwargs):
        material = request.env['material.material'].browse(
            material_id
        )

        if not material.exists():
            return self._json_response({
                'success': False,
                'message': 'Material not found'
            }, 404)

        return self._json_response({
            'success': True,
            'data': self._material_to_dict(material)
        })

    @http.route(
        '/api/materials',
        type='http',
        auth='user',
        methods=['POST'],
        csrf=False
    )
    def create_material(self, **kwargs):
        data = self._get_json_data()

        if data is None:
            return self._json_response({
                'success': False,
                'message': 'Invalid JSON'
            }, 400)

        required_fields = [
            'material_code',
            'material_name',
            'material_type',
            'buy_price',
            'supplier_id'
        ]

        missing_fields = [
            field
            for field in required_fields
            if field not in data
        ]

        if missing_fields:
            return self._json_response({
                'success': False,
                'message': 'Missing required fields',
                'fields': missing_fields
            }, 400)

        allowed_types = [
            'fabric',
            'jeans',
            'cotton'
        ]

        if data['material_type'] not in allowed_types:
            return self._json_response({
                'success': False,
                'message': 'Invalid material_type',
                'allowed_values': allowed_types
            }, 400)

        try:
            buy_price = float(data['buy_price'])
        except (ValueError, TypeError):
            return self._json_response({
                'success': False,
                'message': 'buy_price must be a number'
            }, 400)

        if buy_price < 100:
            return self._json_response({
                'success': False,
                'message': 'Material Buy Price must be greater than or equal to 100.'
            }, 400)

        try:
            supplier_id = int(data['supplier_id'])
        except (ValueError, TypeError):
            return self._json_response({
                'success': False,
                'message': 'supplier_id must be an integer'
            }, 400)

        supplier = request.env['material.supplier'].browse(
            supplier_id
        )

        if not supplier.exists():
            return self._json_response({
                'success': False,
                'message': 'Supplier not found'
            }, 404)

        existing_material = request.env['material.material'].search([
            ('material_code', '=', data['material_code'])
        ], limit=1)

        if existing_material:
            return self._json_response({
                'success': False,
                'message': 'Material Code already exists'
            }, 409)

        try:
            material = request.env['material.material'].create({
                'material_code': data['material_code'],
                'material_name': data['material_name'],
                'material_type': data['material_type'],
                'buy_price': buy_price,
                'supplier_id': supplier_id,
            })
        except ValidationError as error:
            return self._json_response({
                'success': False,
                'message': str(error)
            }, 400)

        return self._json_response({
            'success': True,
            'message': 'Material created successfully',
            'data': self._material_to_dict(material)
        }, 201)

    @http.route(
        '/api/materials/<int:material_id>',
        type='http',
        auth='user',
        methods=['PUT'],
        csrf=False
    )
    def update_material(self, material_id, **kwargs):
        material = request.env['material.material'].browse(
            material_id
        )

        if not material.exists():
            return self._json_response({
                'success': False,
                'message': 'Material not found'
            }, 404)

        data = self._get_json_data()

        if data is None:
            return self._json_response({
                'success': False,
                'message': 'Invalid JSON'
            }, 400)

        values = {}

        if 'material_code' in data:
            existing_material = request.env['material.material'].search([
                ('material_code', '=', data['material_code']),
                ('id', '!=', material_id)
            ], limit=1)

            if existing_material:
                return self._json_response({
                    'success': False,
                    'message': 'Material Code already exists'
                }, 409)

            values['material_code'] = data['material_code']

        if 'material_name' in data:
            values['material_name'] = data['material_name']

        if 'material_type' in data:
            allowed_types = [
                'fabric',
                'jeans',
                'cotton'
            ]

            if data['material_type'] not in allowed_types:
                return self._json_response({
                    'success': False,
                    'message': 'Invalid material_type',
                    'allowed_values': allowed_types
                }, 400)

            values['material_type'] = data['material_type']

        if 'buy_price' in data:
            try:
                buy_price = float(data['buy_price'])
            except (ValueError, TypeError):
                return self._json_response({
                    'success': False,
                    'message': 'buy_price must be a number'
                }, 400)

            if buy_price < 100:
                return self._json_response({
                    'success': False,
                    'message': 'Material Buy Price must be greater than or equal to 100.'
                }, 400)

            values['buy_price'] = buy_price

        if 'supplier_id' in data:
            try:
                supplier_id = int(data['supplier_id'])
            except (ValueError, TypeError):
                return self._json_response({
                    'success': False,
                    'message': 'supplier_id must be an integer'
                }, 400)

            supplier = request.env['material.supplier'].browse(
                supplier_id
            )

            if not supplier.exists():
                return self._json_response({
                    'success': False,
                    'message': 'Supplier not found'
                }, 404)

            values['supplier_id'] = supplier_id

        if not values:
            return self._json_response({
                'success': False,
                'message': 'No fields to update'
            }, 400)

        try:
            material.write(values)
        except ValidationError as error:
            return self._json_response({
                'success': False,
                'message': str(error)
            }, 400)

        return self._json_response({
            'success': True,
            'message': 'Material updated successfully',
            'data': self._material_to_dict(material)
        })

    @http.route(
        '/api/materials/<int:material_id>',
        type='http',
        auth='user',
        methods=['DELETE'],
        csrf=False
    )
    def delete_material(self, material_id, **kwargs):
        material = request.env['material.material'].browse(
            material_id
        )

        if not material.exists():
            return self._json_response({
                'success': False,
                'message': 'Material not found'
            }, 404)

        material.unlink()

        return self._json_response({
            'success': True,
            'message': 'Material deleted successfully'
        })