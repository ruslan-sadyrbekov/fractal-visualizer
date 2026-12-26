"""Bounded, vectorised Mandelbrot and Newton-basin visualisation."""
import numpy as np
from flask import Flask, request, render_template_string
from matplotlib.figure import Figure
from io import BytesIO
import base64


def mandelbrot(grid, iterations=80, radius=2):
    z = np.zeros_like(grid)
    active = np.ones(grid.shape, dtype=bool)
    image = np.full(grid.shape, iterations, dtype=int)
    for step in range(1, iterations + 1):
        z[active] = z[active] ** 2 + grid[active]
        escaped = active & (np.abs(z) > radius)
        image[escaped] = step
        active[escaped] = False
    return image


def newton(grid, iterations=80, tolerance=1e-06):
    z = grid.copy()
    coefficients = [1, 1, 1, 1, 1, 1, 0]
    roots = np.roots(coefficients)
    labels = np.full(z.shape, -1, dtype=int)
    active = np.ones(z.shape, dtype=bool)
    with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
        for _ in range(iterations):
            derivative = np.polyval([6, 5, 4, 3, 2, 1], z)
            active &= np.isfinite(z) & (np.abs(derivative) > 1e-12)
            z[active] -= np.polyval(coefficients, z[active]) / derivative[active]
            for i, root in enumerate(roots):
                converged = active & (np.abs(z - root) < tolerance)
                labels[converged] = i
                active[converged] = False
    return labels


app = Flask(__name__)

TEMPLATE = '''
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Fractal Lab</title>
    <style>
        body {
            font: 18px/1.6 system-ui;
            max-width: 920px;
            margin: 40px auto;
            padding: 20px;
            background: #101e2a;
            color: #edf3ed;
        }
        select, input, button {
            padding: 10px;
            font: inherit;
            max-width: 100%;
        }
        img {
            max-width: 100%;
            height: auto;
        }
    </style>
</head>
<body>
    <h1>Fractal Lab</h1>
    <p>Explore a Mandelbrot set or Newton basins for z⁶ + z⁵ + z⁴ + z³ + z² + z.</p>
    <form method="post">
        <label>Fractal
            <select name="kind">
                <option value="mandelbrot" {% if kind == 'mandelbrot' %}selected{% endif %}>
                    Mandelbrot
                </option>
                <option value="newton" {% if kind == 'newton' %}selected{% endif %}>
                    Newton basins
                </option>
            </select>
        </label>
        <label>Resolution
            <input name="size" type="number" min="32" max="500" value="{{ size }}">
        </label>
        <button>Render</button>
    </form>
    {% if error %}
        <p role="alert">{{ error }}</p>
    {% endif %}
    {% if image %}
        <p><img src="data:image/png;base64,{{ image }}" alt="{{ kind }} fractal"></p>
    {% endif %}
    <p>Fixed domain −2 to 2 on both axes with 80 iterations.
       Dark regions in Newton mode did not converge within this limit.</p>
</body>
</html>
'''


def render_plot(kind, size):
    axis = np.linspace(-2, 2, size)
    grid = axis[None, :] + 1j * axis[:, None]
    values = newton(grid) if kind == 'newton' else mandelbrot(grid)
    fig = Figure(figsize=(7, 6))
    ax = fig.subplots()
    if kind == 'newton':
        from matplotlib import colormaps
        cmap = colormaps['viridis'].copy()
        cmap.set_bad('#101e2a')
        masked = np.ma.masked_equal(values, -1)
        ax.imshow(masked,
                  origin='lower', extent=(-2, 2, -2, 2),
                  cmap=cmap, vmin=0, vmax=5)
    else:
        ax.imshow(values, origin='lower', extent=(-2, 2, -2, 2), cmap='magma')
    ax.set(xlabel='Real', ylabel='Imaginary')
    fig.tight_layout()
    buf = BytesIO()
    fig.savefig(buf, format='png')
    return base64.b64encode(buf.getvalue()).decode('ascii')


@app.route('/', methods=['GET', 'POST'])
def index():
    image = None
    kind = request.form.get('kind', 'mandelbrot')
    size = 280
    error = None
    status = 200
    if request.method == 'POST':
        try:
            size = int(request.form.get('size', '280'))
            if not 32 <= size <= 500 or kind not in ['mandelbrot', 'newton']:
                raise ValueError()
            image = render_plot(kind, size)
        except (ValueError, TypeError):
            error = 'Choose a valid fractal and a resolution from 32 to 500.'
            status = 400
    page = render_template_string(TEMPLATE, image=image, kind=kind, size=size, error=error)
    return page, status


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5052, debug=False)
