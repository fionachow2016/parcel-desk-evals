import tempfile, unittest
from unittest.mock import patch
import app

class Demo(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for name,value in [('DB',app.Path(tmp.name)/'test.db'),('MODEL','')]:
            p=patch.object(app,name,value)
            p.start()
            self.addCleanup(p.stop)
    def call(self,q='',action='ask',key='a'):
        return app.api(dict(id=key*32,q=q,action=action))
    def test_search(self):
        self.assertEqual(self.call('password','search')[0][0],'Reset your password')
    def test_multi(self):
        log=self.call('How do I reset my password and where is my invoice?')[0]
        self.assertEqual([m[2] for m in log[1:]],['Reset your password','Download an invoice'])
    def test_steps(self):
        for q,s in zip(['My label won’t print','Yes','Yes','Yes'],['preview','test','retry','']):
            self.assertEqual(self.call(q)[1],s)
    def test_failure(self):
        self.call("My printer failed")
        self.assertEqual(self.call("No")[2],"Open")
    def test_handoff(self):
        self.call("Human agent")
        self.call("More context")
        self.assertEqual(len(self.call(action='queue')),1)
        self.call("I can help","reply")
        self.assertEqual(self.call(action='read')[0][-1][1],"I can help")
        self.assertEqual(self.call(action='read',key='b')[0],[])
        self.assertEqual(self.call(action='close')[2],"Closed")
    def test_unknown(self):
        self.assertEqual(self.call("Do you sell boats?")[2],"Open")
    def test_sensitive(self):
        self.assertEqual(self.call("I was charged twice")[2],"Open")
    @patch('app.urlopen',side_effect=OSError)
    def test_model_failure(self,request):
        app.MODEL="mock"
        self.assertEqual(self.call("track shipment")[2],"Open")
    @patch('app.urlopen')
    def test_model_selection(self,request):
        app.MODEL="mock"
        request.return_value.__enter__.return_value.read.return_value=app.json.dumps({'response':'{"id":1}'})
        self.assertEqual(self.call("track shipment")[0][-1][2],"Track a shipment")
    def test_http(self):
        from io import BytesIO
        from unittest.mock import Mock
        body=b'{"action":"search"}'
        for req,expected in [(b'GET /',b'Parcel Desk'),(b'POST /api',b'Track a shipment')]:
            sock=Mock()
            sock.makefile.return_value=BytesIO(req+b' HTTP/1.0\r\nHost: 127.0.0.1:8765\r\nOrigin: http://127.0.0.1:8765\r\nContent-Type: application/json\r\nContent-Length: '+str(len(body)).encode()+b'\r\n\r\n'+body)
            app.Handler(sock,('localhost',123),None)
            self.assertIn(expected,b''.join(c.args[0] for c in sock.sendall.call_args_list))
