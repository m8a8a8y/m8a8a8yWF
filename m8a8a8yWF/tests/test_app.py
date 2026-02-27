import unittest
from app import app, socketio

class M8a8a8yWFTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.socketio = socketio.test_client(app)

    def test_index_page(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'm8a8a8yWF', response.data)

    def test_socket_connection(self):
        self.assertTrue(self.socketio.is_connected())

    def test_start_deauth_missing_args(self):
        self.socketio.emit('start_deauth', {})
        received = self.socketio.get_received()
        # Look for the error message
        error_msg = next((x for x in received if x['name'] == 'error'), None)
        self.assertIsNotNone(error_msg)
        self.assertEqual(error_msg['args'][0]['message'], 'Missing MAC addresses')

if __name__ == '__main__':
    unittest.main()
