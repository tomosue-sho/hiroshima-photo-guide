import os

from storages.backends.s3 import S3Storage


class PrivateArchiveStorage(S3Storage):
    def __init__(self, **kwargs):
        kwargs.setdefault(
            "bucket_name",
            "private-archive",
        )

        kwargs.setdefault(
            "access_key",
            os.environ["PRIVATE_R2_ACCESS_KEY_ID"],
        )

        kwargs.setdefault(
            "secret_key",
            os.environ["PRIVATE_R2_SECRET_ACCESS_KEY"],
        )

        kwargs.setdefault(
            "endpoint_url",
            f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com",
        )

        kwargs.setdefault("region_name", "auto")
        kwargs.setdefault("signature_version", "s3v4")
        kwargs.setdefault("default_acl", None)
        kwargs.setdefault("querystring_auth", False)
        kwargs.setdefault("custom_domain", None)
        kwargs.setdefault("file_overwrite", False)

        super().__init__(**kwargs)
