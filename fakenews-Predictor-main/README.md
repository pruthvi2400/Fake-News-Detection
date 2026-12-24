# News Lens · Fake News Detection

A local Flask app for comparing four text classifiers. Paste at least ten English words from an article and select **Analyze article**. A majority of three or four votes determines the displayed prediction. A tie appears as **Even split**.

## Run on Windows

With Python 3.10 installed, open PowerShell in this folder.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B app.py
```

After setup, double-click **Start News Lens.cmd** and visit http://127.0.0.1:5000 when Flask starts. Use Ctrl+C to stop the local server.

The first launch trains the models from Fake.csv and True.csv and can take several minutes. Later launches reuse models.joblib. Only load caches you generated yourself. After changing the datasets, dependencies or training code, stop the server and rebuild the cache.

```powershell
.\.venv\Scripts\python.exe -B fakenews.py
.\.venv\Scripts\python.exe -B -m unittest -v
```

## Method and limitations

The training script reads the text column, removes links, HTML tags, numbers and the Reuters name, and keeps English alphabetic tokens. It drops empty articles, collapses identical cleaned texts and excludes conflicting labels. A stratified 75/25 split with seed 42 keeps the test articles out of TF-IDF fitting.

Logistic regression, decision tree, gradient boosting and random forest each cast one vote. The training command prints each model's accuracy on the held-out portion. The saved models use the training portion only.

The labels come from the filenames. Style, topic and source can influence predictions. Similar stories may occur across the split. Results do not establish factual accuracy or predict performance on current events. Check claims against primary sources before sharing.
