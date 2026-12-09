# Portable ROS 2 Humble environment for this workspace (works on Linux, macOS and Windows with Docker).
FROM osrf/ros:humble-desktop

ARG USER_NAME=ros
ARG USER_UID=1000
ARG USER_GID=1000

RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        sudo git nano build-essential python3-colcon-common-extensions python3-rosdep \
        python3-vcstool bash-completion mesa-utils \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid ${USER_GID} ${USER_NAME} \
    && useradd --uid ${USER_UID} --gid ${USER_GID} -m -s /bin/bash ${USER_NAME} \
    && printf '%s ALL=(ALL) NOPASSWD:ALL\n' "${USER_NAME}" > /etc/sudoers.d/${USER_NAME} \
    && chmod 0440 /etc/sudoers.d/${USER_NAME}

RUN printf '\nsource /opt/ros/humble/setup.bash\n[ ! -f ~/ros2_ws/install/setup.bash ] || source ~/ros2_ws/install/setup.bash\n' \
    >> /home/${USER_NAME}/.bashrc

USER ${USER_NAME}
WORKDIR /home/${USER_NAME}/ros2_ws
CMD ["bash"]
