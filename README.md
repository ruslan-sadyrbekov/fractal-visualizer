# Fractal visualizer

Explore which starting points converge to each of the six roots of z⁶ + z⁵ + z⁴ + z³ + z² + z. Each color identifies one root. Dark background pixels mark unresolved points.

![Newton basins at 280 samples per axis](newton.png)

## Run locally with Python 3.13

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python app.py
```

Open http://127.0.0.1:5052/ and select Newton basins or Mandelbrot. Choose 32–500 samples per axis and click Render. NumPy generates the grid on [−2, 2]². The Mandelbrot view displays escape times. With a cutoff of 80 iterations, an unresolved point may still escape later.

Based on Ruslan Sadyrbekov’s original Flask and Matplotlib project. The bounded, vectorized version and tests were prepared with Codex assistance.
