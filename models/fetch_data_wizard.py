from email.policy import default
from odoo.exceptions import AccessError, UserError, ValidationError

from odoo import models,fields
import xmlrpc.client

class FetchData(models.TransientModel):
    _name = 'fetch.data'

    url_db1 = fields.Char(default='http://localhost:8018',required=True)
    data_base = fields.Char()
    username = fields.Char()
    password = fields.Char()


    def done(self):
        url_db1 = self.url_db1
        db_1 = self.data_base
        username_db_1 = self.username
        password_db_1 = self.password

        try:
            common_1 = xmlrpc.client.ServerProxy(f'{url_db1}/xmlrpc/2/common')
            models_1 = xmlrpc.client.ServerProxy(f'{url_db1}/xmlrpc/2/object')

            uid_db1 = common_1.authenticate(db_1, username_db_1, password_db_1, {})

            if uid_db1 == False:
                raise UserError(" Invalid username or password.")

            if uid_db1:

                db_1_orders = models_1.execute_kw(
                    db_1, uid_db1, password_db_1,
                    'purchase.order', 'search_read', [[]],
                    {'fields': ['partner_id', 'date_order', 'date_planned', 'state', 'user_id']}
                )

                url_db2 = "http://localhost:8018"
                db_2 = 'odoo_18'
                username_db_2 = 'admin'
                password_db_2 = 'admin'
                common_2 = xmlrpc.client.ServerProxy('{}/xmlrpc/2/common'.format(url_db2))
                models_2 = xmlrpc.client.ServerProxy('{}/xmlrpc/2/object'.format(url_db2))
                version_db2 = common_2.version()

                uid_db2 = common_2.authenticate(db_2, username_db_2, password_db_2, {})

                for order in db_1_orders:
                    print('Order:', order)

                    new_po_id = models_2.execute_kw(
                        db_2, uid_db2, password_db_2,
                        'purchase.order', 'create',
                        [{
                            'partner_id': order['partner_id'][0],
                            'date_order': order['date_order'],
                            'date_planned': order['date_planned'],
                            'state': order['state'],
                            'user_id': order['user_id'][0],
                        }]
                    )
                    print(f'Created PO  ID: {new_po_id}')

                    db_1_orders_line = models_1.execute_kw(
                        db_1, uid_db1, password_db_1,
                        'purchase.order.line', 'search_read',
                        [[['order_id', '=', order['id']]]],
                        {'fields': ['order_id', 'product_id', 'name', 'product_qty', 'price_unit', 'product_uom']}
                    )

                    for line in db_1_orders_line:
                        print('Line:', line)

                        new_line_id = models_2.execute_kw(
                            db_2, uid_db2, password_db_2,
                            'purchase.order.line', 'create',
                            [{
                                'order_id': new_po_id,
                                'product_id': line['product_id'][0],
                                'product_qty': line['product_qty'],
                                'price_unit': line['price_unit'],
                                'product_uom': line['product_uom'][0],
                                'name': line['name'],
                            }]
                        )

                    print('Order transfer completed.')


        except xmlrpc.client.Fault as fault:
            raise UserError('Check Your Data Base Name')


        except Exception as e:
            raise UserError(e)

