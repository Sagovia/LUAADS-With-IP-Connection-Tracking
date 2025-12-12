# Anomaly_Detection_Linux_Activity_Log


## Installation
Use the following command to setup any dependencies:
$ pip install -r requirements.txt


## Usage


## Contributing
When you add any new libraries, make sure that when you push, use:
$ pip freeze > requirements.txt
to save all required libraries/versions automatically to the requirements.txt file

That way, the following command can be used to install all dependencies for easy setup:
$ pip install -r requirements.txt


Also, make sure that, before pushing to the repo, you don't break any existing functionality by running the existing unit tests.

To check to make sure the unit tests still pass, use the following command:
$ pytest

Avoid pushing if any unit tests fail.


## Conventions
Conventions I'm using to help make types more obvious (type hints):
- Use varName : varType for properties in classes and method headers to explicitly state variable type
- Use myFunction() -> returnType to explicitly state return type for functions
- Use myFunction(argument1Name=argument1Value, argument2Name=argument2Value, ...) to explicitly state which values apply to which arguments


## Contributors
- Dylan Silva-Rivas
- Samuel Scott
- Scheamus Brady
- Audrey Loisy

## License

[MIT](https://choosealicense.com/licenses/mit/)
