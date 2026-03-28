# How to Run Your Streamlit App

It looks like you installed `streamlit` inside your virtual environment, but when you run the command in the terminal, it throws a "module not found" error because the **virtual environment is not activated** in that specific terminal session.

Here are the step-by-step instructions to properly run the `Bioautomate` project:

## Step 1: Open a Terminal in Your Project Directory
Make sure your terminal is opened to the `Bioautomate` folder:
```powershell
cd "c:\Users\ALIEU CSAY\Desktop\Study\Bioautomate"
```

## Step 2: Activate the Virtual Environment
Before running your app, you must tell your terminal to use the `venv` virtual environment. Run the following command (assuming you're using PowerShell on Windows):

```powershell
.\venv\Scripts\Activate.ps1
```

> **Note**: If you are using Command Prompt (`cmd`) instead of PowerShell, run: `.\venv\Scripts\activate.bat`.
>
> If you get an *execution policy error* in PowerShell when trying to activate, run this command once as an administrator or in your terminal: `Set-ExecutionPolicy Unrestricted -Scope CurrentUser`, then try activating again.

Once activated, you should see `(venv)` appear at the beginning of your terminal prompt. This means you are now using the correct Python environment.

## Step 3: Verify or Install Dependencies
Now that you are *inside* the environment, make sure your required libraries (like `streamlit` and `plotly`) are installed. You can install them with:

```powershell
pip install streamlit pandas plotly matplotlib
```

## Step 4: Run the App
Finally, you can start the Streamlit application using your `main.py` entry point:

```powershell
streamlit run main.py
```

Streamlit will launch and open the app automatically in your default web browser!
