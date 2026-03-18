# Data Recording

ROS 2 node for flexible rosbag recording with service-based start/stop control. Supports topic filtering (include/exclude modes), automatic bag splitting, and metadata file copying.

## Packages

| Package | Description |
|---------|-------------|
| `data_recording` | Python ROS 2 node wrapping `ros2 bag record` with service interfaces |
| `data_recording_msgs` | Custom service definition for extended recording control |

## Installation

```bash
colcon build --packages-select data_recording data_recording_msgs
```

## Usage

```bash
ros2 launch data_recording data_recording.launch.py
```

Pass a custom config file:

```bash
ros2 launch data_recording data_recording.launch.py data_recording_param:=/path/to/config.yaml
```

## Services

| Service | Type | Description |
|---------|------|-------------|
| `/data_recording/start_recording` | `std_srvs/Trigger` | Start recording with default prefix |
| `/data_recording/start_recording_extended` | `data_recording_msgs/DataRecording` | Start with custom bagname extension |
| `/data_recording/stop_recording` | `std_srvs/Trigger` | Stop recording |

Example:

```bash
ros2 service call /data_recording/start_recording std_srvs/srv/Trigger
ros2 service call /data_recording/stop_recording std_srvs/srv/Trigger
```

## Published Topics

| Topic | Type | Description |
|-------|------|-------------|
| `/diagnostics/data_recording` | `diagnostic_msgs/DiagnosticArray` | Recording status diagnostics |
| `/data_recording/recording_state` | `std_msgs/Bool` | Whether recording is active |

## Configuration

See `data_recording/config/data_recording.param.yaml` for defaults.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `output_directory` | `$HOME/MOLISENS/bagfiles` | Where to save bagfiles |
| `prefix` | `test` | Bagfile name prefix |
| `autostart_recording` | `false` | Start recording on node startup |
| `recording_mode` | `all` | `all`, `include` (only listed topics), or `exclude` (all except listed) |
| `topics_include` | `[]` | Topics to record in `include` mode (supports regex) |
| `topics_exclude` | `[]` | Topics to skip in `exclude` mode |
| `split_size_mb` | `10000` | Split bag after this size (MB), 0 = no split |
| `storage_format` | `mcap` | Bag format (`mcap` or `sqlite3`) |
| `timestamp_name` | `true` | Append datetime to bagfile name |
| `qos_profile_overrides` | `false` | Use custom QoS profile file |
| `qos_profile_overrides_file` | `""` | Path to QoS overrides YAML |
| `copy_extra_files_to_bag` | `false` | Copy additional files to bag directory |
| `files_to_copy` | `[]` | List of file paths to copy |

## License

Apache 2.0
