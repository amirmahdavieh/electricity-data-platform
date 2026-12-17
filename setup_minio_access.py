import os
import secrets
import shlex
import subprocess

from pathlib import Path
from dotenv import load_dotenv
from minio import Minio
from minio.commonconfig import ENABLED
from minio.versioningconfig import VersioningConfig

from ingestion.minio_access import BUCKETS, KEYS, local_endpoint


def admin_client():

    return Minio(
        endpoint=local_endpoint(),
        access_key=os.environ["MINIO_ROOT_USER"],
        secret_key=os.environ["MINIO_ROOT_PASSWORD"],
        secure=False
    )


def setup_test_bucket():

    client = admin_client()
    bucket = BUCKETS["test"]

    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)

    if client.get_bucket_versioning(bucket).status != ENABLED:
        client.set_bucket_versioning(
            bucket,
            VersioningConfig(ENABLED)
        )

    if client.get_bucket_versioning(bucket).status != ENABLED:
        raise RuntimeError("Test bucket versioning is unavailable.")


def private_file(path, flags):

    return os.open(path, flags, 0o600)


def prepare_keys(role):

    KEYS.mkdir(mode=0o700, exist_ok=True)

    path = KEYS / (role + ".key")

    if not path.exists():

        username = "edp-" + role + "-" + secrets.token_hex(5)

        password = secrets.token_hex(20)

        with open(
            path,
            "x",
            encoding="utf-8",
            opener=private_file
        ) as file:

            file.write(username + "\n" + password + "\n")

    return path.read_text(
        encoding="utf-8"
    ).splitlines()


def provision():

    container = subprocess.check_output(
        ["docker", "compose", "ps", "-q", "minio"],
        text=True
    ).strip()

    if not container or len(container.splitlines()) != 1:
        raise RuntimeError("Start the minio Compose service first.")

    setup_test_bucket()

    root = shlex.quote(os.environ["MINIO_ROOT_USER"])
    secret = shlex.quote(os.environ["MINIO_ROOT_PASSWORD"])

    commands = [
        "set -eu",
        f"mc alias set local http://127.0.0.1:9000 {root} {secret}"
    ]

    for role in BUCKETS:

        username, password = prepare_keys(role)

        policy = Path(
            "minio_policies",
            role + ".json"
        ).read_text(encoding="utf-8")

        user = shlex.quote(username)
        key = shlex.quote(password)
        name = shlex.quote(username + "-policy")

        commands.extend([
            f"printf '%s' {shlex.quote(policy)} > /tmp/policy.json",
            f"mc admin policy create local {name} /tmp/policy.json",
            f"if ! mc admin user info local {user} >/dev/null 2>&1; then",
            f"  mc admin user add local {user} {key}",
            "fi",
            f"mc admin policy attach local {name} --user {user}"
        ])

    result = subprocess.run(
        [
            "docker", "run", "--rm", "-i",
            "--network", "container:" + container,
            "--entrypoint", "/bin/bash",
            "quay.io/minio/aistor/mc:RELEASE.2025-12-19T20-11-44Z"
        ],
        input=("\n".join(commands) + "\n").encode("utf-8"),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE
    )

    if result.returncode:

        message = result.stderr.decode("utf-8", errors="replace")

        for value in [
            os.environ["MINIO_ROOT_PASSWORD"],
            os.environ["MINIO_ROOT_USER"]
        ]:
            message = message.replace(value, "***")

        for role in BUCKETS:
            message = message.replace(
                prepare_keys(role)[1],
                "***"
            )

        raise RuntimeError("MinIO setup failed. " + message)

    print("Accounts configured.")


if __name__ == "__main__":

    load_dotenv()

    provision()
