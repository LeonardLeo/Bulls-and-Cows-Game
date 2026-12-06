from pathlib import Path
import zipfile
root=Path(__file__).resolve().parent
out=root/"dist"
out.mkdir(exist_ok=True)
with zipfile.ZipFile(out/"Bulls-and-Cows.zip","w",zipfile.ZIP_DEFLATED) as z:
    for f in ["app.py","engine.py","README.md","requirements.txt","test_game.py","benchmark.py","package_app.py","ABOUT.md","templates/index.html","static/style.css"]:
        z.write(root/f,f)
with zipfile.ZipFile(out/"Bulls-and-Cows.zip") as z:
    assert z.testzip() is None
    print(z.namelist())
