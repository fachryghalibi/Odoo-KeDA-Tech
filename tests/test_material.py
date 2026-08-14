from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError


class TestMaterial(TransactionCase):

    def setUp(self):
        super(TestMaterial, self).setUp()

        self.supplier = self.env['material.supplier'].create({
            'name': 'Test Supplier',
            'active': True,
        })

    def test_create_supplier(self):
        supplier = self.env['material.supplier'].create({
            'name': 'Supplier Test',
            'active': True,
        })

        self.assertTrue(supplier.id)
        self.assertEqual(supplier.name, 'Supplier Test')
        self.assertTrue(supplier.active)

    def test_create_material(self):
        material = self.env['material.material'].create({
            'material_code': 'TEST-CREATE-001',
            'material_name': 'Test Material',
            'material_type': 'fabric',
            'buy_price': 200000,
            'supplier_id': self.supplier.id,
        })

        self.assertTrue(material.id)
        self.assertEqual(material.material_code, 'TEST-CREATE-001')
        self.assertEqual(material.material_name, 'Test Material')
        self.assertEqual(material.material_type, 'fabric')
        self.assertEqual(material.buy_price, 200000)
        self.assertEqual(material.supplier_id.id, self.supplier.id)

    def test_buy_price_minimum(self):
        with self.assertRaises(ValidationError):
            self.env['material.material'].create({
                'material_code': 'TEST-PRICE-001',
                'material_name': 'Invalid Price Material',
                'material_type': 'cotton',
                'buy_price': 99,
                'supplier_id': self.supplier.id,
            })

    def test_material_code_unique(self):
        self.env['material.material'].create({
            'material_code': 'TEST-UNIQUE-001',
            'material_name': 'First Material',
            'material_type': 'fabric',
            'buy_price': 200000,
            'supplier_id': self.supplier.id,
        })

        with self.assertRaises(Exception):
            self.env['material.material'].create({
                'material_code': 'TEST-UNIQUE-001',
                'material_name': 'Duplicate Material',
                'material_type': 'fabric',
                'buy_price': 200000,
                'supplier_id': self.supplier.id,
            })

    def test_material_type(self):
        material = self.env['material.material'].create({
            'material_code': 'TEST-TYPE-001',
            'material_name': 'Cotton Material',
            'material_type': 'cotton',
            'buy_price': 150000,
            'supplier_id': self.supplier.id,
        })

        self.assertEqual(material.material_type, 'cotton')

    def test_supplier_relation(self):
        material = self.env['material.material'].create({
            'material_code': 'TEST-SUPPLIER-001',
            'material_name': 'Supplier Material',
            'material_type': 'jeans',
            'buy_price': 250000,
            'supplier_id': self.supplier.id,
        })

        self.assertEqual(material.supplier_id.id, self.supplier.id)
        self.assertEqual(material.supplier_id.name, 'Test Supplier')

    def test_update_material(self):
        material = self.env['material.material'].create({
            'material_code': 'TEST-UPDATE-001',
            'material_name': 'Old Name',
            'material_type': 'fabric',
            'buy_price': 100000,
            'supplier_id': self.supplier.id,
        })

        material.write({
            'material_name': 'Updated Name',
            'buy_price': 150000,
        })

        self.assertEqual(material.material_name, 'Updated Name')
        self.assertEqual(material.buy_price, 150000)

    def test_delete_material(self):
        material = self.env['material.material'].create({
            'material_code': 'TEST-DELETE-001',
            'material_name': 'Delete Material',
            'material_type': 'jeans',
            'buy_price': 200000,
            'supplier_id': self.supplier.id,
        })

        material_id = material.id
        material.unlink()

        deleted_material = self.env['material.material'].browse(material_id)

        self.assertFalse(deleted_material.exists())