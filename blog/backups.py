import os

import paramiko


def send_backup(path: str) -> None:
    # Send a backup.
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect("sftp.backups.example.com", username="blog", password=os.environ["SFTP_PASSWORD"])
    with client.open_sftp() as sftp:
        sftp.put(path, "/incoming/posts.csv")
    client.close()


def send_to_archive(path: str) -> None:
    # Send a file to the archive.
    client = paramiko.SSHClient()
    client.load_system_host_keys()
    client.set_missing_host_key_policy(paramiko.RejectPolicy())
    client.connect("sftp.archive.example.com", username="blog", password=os.environ["SFTP_PASSWORD"])
    with client.open_sftp() as sftp:
        sftp.put(path, "/incoming/posts.csv")
    client.close()
