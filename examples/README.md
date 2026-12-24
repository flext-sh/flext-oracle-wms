# FLEXT Oracle WMS - Usage Examples

<!-- TOC START -->
<!-- TOC END -->

## Examples

| File                                                                                           | What it shows                                                  |
| ---------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| [example_01_basic_usage.py](example_01_basic_usage.py)                                         | Client setup, entity discovery and a basic data query          |
| [example_02_configuration.py](example_02_configuration.py)                                     | Settings from the environment and their validation             |
| [example_02_singleton_config.py](example_02_singleton_config.py)                               | `FlextOracleWmsSettings` as the shared settings of the process |
| [example_03_complete_functionality_showcase.py](example_03_complete_functionality_showcase.py) | The features of the library in one run                         |

## Run

The examples call a real Oracle WMS Cloud instance. Provision the environment with
`make setup`, set the variables that the example reads, and run it from the repository
root:

```bash
export FLEXT_ORACLE_WMS_ORACLEWMS__BASE_URL="https://your-wms.oraclecloud.com"
export FLEXT_ORACLE_WMS_ORACLEWMS__USERNAME="your_username"
export FLEXT_ORACLE_WMS_ORACLEWMS__PASSWORD="your_password"
python -m examples.example_01_basic_usage
```

Never write a credential in an example.
