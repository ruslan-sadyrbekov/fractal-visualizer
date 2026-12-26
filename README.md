# Fractal visualizer

I built a small Flask app to explore how the starting point changes the result of Newton’s method. Each color represents one of the six roots of z⁶ + z⁵ + z⁴ + z³ + z² + z. Dark background pixels show where the method did not converge within 80 iterations.

![Newton basins at 280 samples per axis](newton.png)

## Run with Python 3.13

Use a virtual environment.

~~~sh
python -m pip install -r requirements.txt
python -m unittest -v
python app.py
~~~

Open http://127.0.0.1:5052/ and choose **Newton basins** at resolution 280 to reproduce the plot. Switch to **Mandelbrot** and click **Render** to see how quickly points escape.

Both views sample the interval −2 to 2 on each axis. You can choose 32–500 samples per axis. A higher resolution adds more starting points but keeps the same iteration limit. A point that stays bounded for 80 steps may still escape later.
