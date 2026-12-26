import unittest
import numpy as np
from app import app, mandelbrot, newton


class Fractals(unittest.TestCase):
    def test_roots(self):
        grid = np.roots([1, 1, 1, 1, 1, 1, 0])
        self.assertEqual(set(newton(grid)), set(range(6)))

    def test_escape(self):
        self.assertEqual(mandelbrot(np.array([0j, 3j])).tolist(), [80, 1])

    def test_render(self):
        client = app.test_client()
        self.assertEqual(client.get('/').status_code, 200)
        for kind in ('mandelbrot', 'newton'):
            result = client.post('/', data={'kind': kind, 'size': 64})
            self.assertIn(b'data:image/png;base64,iVBOR', result.data)
        self.assertEqual(client.post('/', data={'size': 501}).status_code, 400)
