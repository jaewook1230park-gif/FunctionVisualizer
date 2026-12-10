# 📈 Visual Function

**See any math function, instantly.**
FunctionVision is a [Streamlit](https://streamlit.io) app that turns mathematical expressions into interactive graphs, so you can explore how functions behave by typing, tweaking, and zooming.

<!-- Replace with a real screenshot or GIF once the app is running -->
<!-- ![FunctionVision demo](docs/demo.gif) -->

---

## ✨ Features

- **Type a function, get a graph**: enter expressions like `sin(x) * x**2` and see them plotted immediately
- **Interactive plots**: zoom, pan, and hover to read exact values
- **Adjustable range and resolution**: control the x-axis range and the number of sample points
- **Multiple functions**: overlay several functions on one chart to compare them
- **Safe expression parsing**: expressions are parsed symbolically, never run with `eval`
- **Clear error messages**: friendly feedback for invalid syntax or undefined values

> 💡 Edit this list to match what your app actually does.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9 or newer
- `pip` (or another package manager such as `uv` or `conda`)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/FunctionVision.git
cd FunctionVision

# 2. (Recommended) Create a virtual environment
python -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

### Run the app

```bash
streamlit run app.py
```

Streamlit will open the app in your browser, usually at <http://localhost:8501>.

---

## 🧭 Usage

1. Type a function of `x` into the input box, for example `x**2 - 3*x + 2`.
2. Set the **x range** and **number of points** in the sidebar.
3. Click **Add function** to overlay more curves.
4. Hover over the graph to read values, and use the toolbar to zoom, pan, or download the image.

### Supported syntax

| You type        | Meaning                |
| --------------- | ---------------------- |
| `x**2`          | x squared              |
| `sin(x)`, `cos(x)`, `tan(x)` | Trigonometric functions |
| `exp(x)`        | e to the power of x    |
| `log(x)`        | Natural logarithm      |
| `sqrt(x)`       | Square root            |
| `abs(x)`        | Absolute value         |
| `pi`, `e`       | Constants              |

---

## 🗂️ Project Structure

```
FunctionVision/
├── app.py               # Streamlit entry point (UI layout)
├── requirements.txt     # Python dependencies
├── functionvision/
│   ├── __init__.py
│   ├── parser.py        # Turns text into callable functions
│   ├── plotting.py      # Builds the charts
│   └── utils.py         # Shared helpers
├── tests/
│   └── test_parser.py   # Unit tests
├── docs/                # Screenshots and extra documentation
├── .gitignore
├── LICENSE
└── README.md
```

> 💡 Adjust this tree to match your real layout.

---

## 🛠️ Tech Stack

- [Streamlit](https://streamlit.io): web UI
- [NumPy](https://numpy.org): numerical computation
- [SymPy](https://www.sympy.org): safe expression parsing
- [Plotly](https://plotly.com/python/): interactive charts

---

## 🧪 Testing

```bash
pip install pytest
pytest
```

---

## 🗺️ Roadmap

- [ ] Parametric and polar plots
- [ ] Derivative and integral overlays
- [ ] 3D surface plots
- [ ] Export graphs as PNG / SVG
- [ ] Shareable links for saved graphs

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "Add my feature"`
4. Push the branch: `git push origin feature/my-feature`
5. Open a Pull Request

---

## 📄 License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.

---

## 🙏 Acknowledgments

Built with Streamlit and the amazing open-source Python scientific community.
