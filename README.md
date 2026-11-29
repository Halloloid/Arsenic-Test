# Bengal Basin Arsenic Risk

Have you ever stopped to think about what is in the water you drink?

For millions of people in the Bengal basin, the answer is something they cannot see, smell or taste. Arsenic seeps naturally out of the river sediments into the groundwater, and the water that comes out of a village well can look perfectly clean while slowly poisoning the family that drinks it. There is no bad taste to warn you and no cloudy colour to give it away. The damage builds up quietly over years: skin lesions first, and later cancers, heart disease and damage to children's development. It has been called the largest mass poisoning of a population in history.

The frustrating part is that the problem is not the same everywhere. One well can be safe while its neighbour, a few metres away, is not. The only real way to know is a lab test, and testing every well across a region this size costs money, time and people that are always in short supply.

So this project asks a practical question: if you cannot test everything, can you at least know where to look first?

Using a large public survey of wells across the region, the app learns where unsafe water tends to turn up, based on where a well is and how deep it goes. You can type in a location and a depth and get an honest estimate of the risk. You can see on a map where the contaminated wells cluster. And you can watch how different testing strategies compare when you only have a limited budget, so that each test is spent on a well that actually matters.

It does not replace a lab test, and it does not pretend to. What it does is help point scarce attention in the right direction.

## What you can do in the app

- Check a single well: enter latitude, longitude and depth, and see a risk score against a safety cut-off.
- Explore the survey map: see where wells above the WHO limit of 10 micrograms per litre are concentrated.
- Read the model results: the scores come from block-wise cross-validation, where whole map blocks are held out so the model is never tested on wells right next to ones it has already seen.
- Compare testing strategies: see how many unsafe wells each approach finds for the same number of tests.

## What is in this folder

```
your-folder/
├── app.py              the Streamlit app
├── model.pkl           the trained model
├── wells.csv           the survey data used for the maps
├── meta.json           metrics, cut-off and chart data exported from the notebook
├── requirements.txt    the Python packages the app needs
└── .streamlit/
    └── config.toml     locks the app to a readable light theme
```

The three files `model.pkl`, `wells.csv` and `meta.json` are created by running `export_cell.py` as the last cell of the training notebook. If any of them is missing, the app will tell you.

## Getting it running

You will need Python 3.9 or newer and Git installed. Everything below happens in a terminal: Command Prompt or PowerShell on Windows, Terminal on macOS.

### Step 1: Get the code

```
git clone https://github.com/<your-username>/<repo-name>.git
```

This copies the project onto your computer. It only takes a few seconds, but if the repository includes the model and data files it may take a little longer on a slow connection, so give it a moment.

```
cd <repo-name>
```

This moves you into the project folder. It is instant. Every command from here on needs to be run from inside this folder, so if something later says a file is missing, check that you are still here.

### Step 2: Create a virtual environment

A virtual environment is a private box for this project's packages, so nothing here interferes with other Python projects on your machine. When you are finished with the project, you can delete the box and your system stays exactly as it was.

On Windows:

```
python -m venv venv
```

On macOS or Linux:

```
python3 -m venv venv
```

This creates a new folder called `venv`. It usually finishes in a few seconds, and you will not see much output, which is normal. If the terminal looks like it did nothing, that means it worked.

### Step 3: Activate the virtual environment

On Windows (Command Prompt):

```
venv\Scripts\activate
```

On Windows (PowerShell):

```
venv\Scripts\Activate.ps1
```

If PowerShell refuses with a message about scripts being disabled, run `Set-ExecutionPolicy -Scope Process RemoteSigned` first and then try again. That setting only lasts for the current window.

On macOS or Linux:

```
source venv/bin/activate
```

This switches your terminal into the project's private environment. It is instant. You will know it worked because `(venv)` appears at the start of your prompt. If you do not see it, the environment is not active and the next step would install packages in the wrong place, so check before moving on.

### Step 4: Install the packages

```
pip install -r requirements.txt
```

This is the slow one. It downloads and installs everything the app needs, including pandas, scikit-learn and Streamlit, and it can take a few minutes depending on your internet speed. This is a good moment to grab a coffee. A wall of text scrolling past is normal, so be patient and let it finish. You will know it is done when you get your prompt back with a line saying the packages were successfully installed.

If your model was trained with something extra such as XGBoost or LightGBM, make sure it is listed in `requirements.txt` too, otherwise loading `model.pkl` will fail with an import error.

### Step 5: Start the app

```
streamlit run app.py
```

This starts the app and should open it in your browser by itself within a few seconds. If nothing opens, look at the terminal and copy the address it prints, which is usually `http://localhost:8501`, into your browser. The first load can feel a touch slow while the model and data are read, and after that it is quick. Leave this terminal window open for as long as you want to use the app.

### Step 6: Stop the app

Click on the terminal where the app is running and press `Ctrl + C`. The app stops straight away.

```
deactivate
```

This leaves the virtual environment and takes you back to your normal terminal. It is instant. If you are done with the project for good, you can now delete the `venv` folder and everything that was installed goes with it.

## A note on version mismatches

The model file is a pickle, which means it remembers the exact version of scikit-learn it was created with. If you see a warning or a strange error when the app starts, the most likely cause is that the version installed on your machine is different from the one used in the training notebook. Pin the matching version in `requirements.txt`, for example `scikit-learn==1.6.1`, and run the install step again.

## Data

The survey data comes from the DPHE/BGS National Hydrochemical Survey of Bangladesh. A well is counted as unsafe when its arsenic level is above the World Health Organization guideline of 10 micrograms per litre.

## Please read this

This tool gives an estimate, not a measurement. A "likely safe" result does not mean a well is safe, and the model will miss some contaminated wells. If you are making a real decision about drinking water, get the well tested by a certified lab.