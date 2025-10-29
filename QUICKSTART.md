# Quick Start Guide

## For People Who Don't Know Python 🚀

Don't worry! These scripts will handle everything for you.

### macOS/Linux Users

1. **Open Terminal** (Applications → Utilities → Terminal)

2. **Navigate to the project folder:**
   ```bash
   cd "/Users/gss/Views/genai-training/sematic-kernal-simple orcehstration"
   ```

3. **Run the setup (one-time):**
   ```bash
   ./setup.sh
   ```
   This will:
   - Check Python installation
   - Create a virtual environment
   - Install all dependencies
   - Set up configuration files

4. **Edit your Azure credentials:**
   ```bash
   nano .env
   ```
   - Replace `your-resource-name` with your Azure OpenAI resource name
   - Replace `your-api-key-here` with your actual API key
   - Replace deployment name if needed
   - Press `Ctrl+X`, then `Y`, then `Enter` to save

5. **Run any stage:**
   ```bash
   ./run.sh stage1
   ./run.sh stage2
   ./run.sh stage3
   ./run.sh stage4
   ```

6. **For Stage 5 (MCP tools), open TWO terminals:**
   
   Terminal 1:
   ```bash
   ./run.sh mcp
   ```
   
   Terminal 2:
   ```bash
   ./run.sh stage5
   ```

---

### Windows Users

1. **Open Command Prompt or PowerShell**
   - Press `Win+R`, type `cmd`, press Enter

2. **Navigate to the project folder:**
   ```cmd
   cd "C:\path\to\sematic-kernal-simple orcehstration"
   ```

3. **Run the setup (one-time):**
   ```cmd
   setup.bat
   ```
   This will:
   - Check Python installation
   - Create a virtual environment
   - Install all dependencies
   - Set up configuration files

4. **Edit your Azure credentials:**
   ```cmd
   notepad .env
   ```
   - Replace `your-resource-name` with your Azure OpenAI resource name
   - Replace `your-api-key-here` with your actual API key
   - Replace deployment name if needed
   - Save and close

5. **Run any stage:**
   ```cmd
   run.bat stage1
   run.bat stage2
   run.bat stage3
   run.bat stage4
   ```

6. **For Stage 5 (MCP tools), open TWO command prompts:**
   
   Command Prompt 1:
   ```cmd
   run.bat mcp
   ```
   
   Command Prompt 2:
   ```cmd
   run.bat stage5
   ```

---

## Common Issues

### "Python not found" or "Command not found"

**Solution:** Install Python 3.10 or higher
- macOS: `brew install python@3.11` or download from [python.org](https://www.python.org/downloads/)
- Windows: Download from [python.org](https://www.python.org/downloads/) and check "Add Python to PATH"

### "Permission denied" (macOS/Linux)

**Solution:** Make scripts executable
```bash
chmod +x setup.sh run.sh
```

### Azure OpenAI errors

**Solution:** Double-check your `.env` file:
- Endpoint format: `https://your-name.openai.azure.com/` (with trailing slash)
- API key should be the full key from Azure Portal
- Deployment name should match exactly what you created in Azure

### "Module not found" errors

**Solution:** Run setup again
```bash
./setup.sh        # macOS/Linux
setup.bat         # Windows
```

---

## What Each Stage Does

- **Stage 1**: Connects to Azure OpenAI and sends a simple prompt
- **Stage 2**: Adds a Weather skill that the AI can call
- **Stage 3**: Combines Weather + Calendar skills for smart scheduling
- **Stage 4**: Uses AI planner to break down complex goals
- **Stage 5**: Integrates external tools via Model Context Protocol (MCP)

---

## Need Help?

Check the main `README.md` file for detailed documentation.

Happy learning! 🎉
