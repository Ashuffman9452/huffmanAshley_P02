# Maya-Utility-tool
[Repository link](https://github.com/Ashuffman9452/huffmanAshley_P02)

### NOTE!!!!
 I am very mortified to say that Github had not been tracking my project.
 I am remaking the repository and pushing the rest of the changes here to be able to submit the project.
 I sincerely apologize

### What is this tool for?
This project aims to create a tool to help streamline the process of creating AOV Render Layers in Maya.
Instead of adding items such as lights or background objects to a layer individually and grouping them inside of the render settings, this tool will automatically create the layers.
As long as you are grouping items together as you composite your scene, the tool will automatically pull the groups in your hierarchy for you to select and name.

### How to use:

Put FinalProject folder inside Maya scripts folder. 
Then paste command into the Maya Script Editor to run the tool:

import importlib

from FinalProject import AOVGrouperTool

importlib.reload(AOVGrouperTool)
