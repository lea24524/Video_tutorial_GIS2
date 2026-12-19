import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # How to do a Viewshed Analysis with Python:
    # What can you see from the Elisabeth-Hochhaus in Graz?
    """)
    return


@app.cell
def _():
    import rasterio

    return


@app.cell
def _():
    # loading the digital surface model (DSM) through the rasterio library
    return


if __name__ == "__main__":
    app.run()
