import argparse
import datetime
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_ARCH = "amd64"
DEFAULT_KERNELCONF = "QUBES"
REPRODUCIBLE_EPOCH = datetime.datetime.fromisoformat("1970-01-01 00:00:00")

KERNEL_PATCHES = {
    'evtchn_dev.c.patch': 'dev/xen/evtchn/',
    'gntdev.c.patch': 'dev/xen/gntdev/',
    'xen_intr.c.patch': 'dev/xen/bus/',
    'xen_intr.h.patch': 'xen/',
}

DEFAULT_POUDRIERE_PATH = '/usr/local/poudriere/'
DEFAULT_POUDRIERE_DEV_PORT = 'dev'

PKG_ORIGINS = [
    'sysutils/xen-libs',
    'sysutils/qubes-libvchan-xen',
    'sysutils/qubes-db-libs',
    'sysutils/qubes-db',
    'sysutils/qubes-core-qrexec-libs',
    'sysutils/qubes-core-qrexec',
    'sysutils/qubes-utils-libs',
    'sysutils/qubes-utils',
    'sysutils/qubes-core-agent',
    'sysutils/qubes-core-agent-passwordless-root',
]

QUBES_LOCAL_REPO = '''
QubesLocal: {
    url: "file:///tmp/packages",
    enabled: yes
}
'''


class Config:
    def __init__(self, args: argparse.Namespace, base_dir: Path) -> None:
        self.args = args
        self.freebsd_version = args.freebsd_version
        self.base_dir = base_dir
        self.kernel_src_dir = (
            base_dir.joinpath("kernel").joinpath(self.freebsd_version).joinpath("src")
        )
        self.kernel_obj_dir = (
            base_dir.joinpath("kernel").joinpath(self.freebsd_version).joinpath("obj")
        )
        self.base_src_dir = base_dir.joinpath("base").joinpath(self.freebsd_version)
        self.curdir = Path(os.path.dirname(__file__)).absolute()

    def should_rebuild_kernel(self) -> bool:
        return True


class Mdconfig:
    def __init__(self, image: Path) -> None:
        self.image = image
        self.disk = ""
        self.file = ""

    def __enter__(self):
        proc = subprocess.run(
            ["sudo", "mdconfig", "-a", "-t", "vnode", "-f", self.image],
            capture_output=True,
            check=True,
        )

        self.disk = proc.stdout.decode().strip()
        if len(self.disk) == 0:
            raise ValueError(f"failed to create mdconfig for image {self.image}")

        self.file = f"/dev/{self.disk}"

        uid = os.geteuid()
        gid = os.getegid()
        subprocess.run(
            ["sudo", "chown", f"{uid}:{gid}", self.file],
            check=True,
        )

        if (
            Path(self.file).exists() == False
            or Path(self.file).is_char_device() == False
        ):
            self.__exit__()
            raise ValueError(
                f"Failed to create memory disk from system image, disk obtained: {self.file}"
            )
        return self

    def __exit__(self, *_):
        if self.file:
            subprocess.run(["sudo", "mdconfig", "-d", "-u", self.disk], check=True)
        return False


class RootTempDir:
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        self.tmpdir = None
        self.mounted = False

    def __enter__(self):
        proc = subprocess.run(
            ["mktemp", "-d", "-p", self.base_dir], check=True, capture_output=True
        )
        tmpdir = proc.stdout.strip().decode()
        self.tmpdir = tmpdir
        self.mounted = True
        return Path(tmpdir)

    def __exit__(self, *_):
        if self.mounted:
            subprocess.run(["sudo", "rm", "-rf", str(self.tmpdir)], check=True)
            self.mounted = False
        return False


class Mountpoint:
    def __init__(self, src: Path|str, mountpoint: Path, *kwargs, use_fuse2fs: bool = False):
        self.src = src
        self.mountpoint = mountpoint
        self.use_fuse2fs = use_fuse2fs
        self.kwargs = kwargs
        self.mounted = False

    def __enter__(self):
        if self.use_fuse2fs:
            cmd = ["sudo", "fuse2fs", *self.kwargs]
        else:
            cmd = ["sudo", "mount", *self.kwargs]
        cmd.extend([str(self.src), str(self.mountpoint)])
        subprocess.run(cmd, check=True)
        self.mounted = True

    def __exit__(self, *_):
        if self.mounted:
            if subprocess.run(["sudo", "sync"], check=False).returncode != 0:
                print("[warn] sync failed")
            subprocess.run(["sudo", "umount", str(self.mountpoint)], check=True)
            self.mounted = False
        return False


def download_extract(url: str, extract_dir: Path, strip_components: int):
    with tempfile.NamedTemporaryFile() as tmp:
        subprocess.run([
            "fetch",
            "--one-file",
            "--no-redirect",
            "--output",
            tmp.name,
            url,
        ], check=True)

        tmp.flush()

        subprocess.run(
            [
                "sudo",
                "tar",
                "--acls",
                "-xf",
                tmp.name,
                "-C",
                extract_dir,
                "--strip-components",
                str(strip_components),
            ],
            check=True,
        )


def chmod_recursive(path: Path, mode: int):
    for root, _, files in path.walk():
        for file in files:
            root.joinpath(file).chmod(mode)


def fetch_kernel_src(config: Config):
    if not config.kernel_src_dir.exists():
        config.kernel_src_dir.mkdir(parents=True)
        print("[+] fetching kernel sources...")
        download_extract(
            f"https://download.freebsd.org/releases/amd64/amd64/{config.freebsd_version}-RELEASE/src.txz",
            config.kernel_src_dir,
            2,
        )

    guard_file = config.kernel_src_dir.joinpath(".completed")
    if not guard_file.exists():
        subprocess.run(
            [
                "sudo",
                "cp",
                config.curdir.joinpath("kernel/QUBES"),
                config.kernel_src_dir.joinpath(f"sys/{DEFAULT_ARCH}/conf"),
            ],
            check=True,
        )
        subprocess.run(
            [
                "sudo",
                "cp",
                config.curdir.joinpath("kernel/QUBES.debug"),
                config.kernel_src_dir.joinpath(f"sys/{DEFAULT_ARCH}/conf"),
            ],
            check=True,
        )

        for patch, path in KERNEL_PATCHES.items():
            subprocess.run(
                [
                    "sudo",
                    "patch",
                    config.kernel_src_dir.joinpath("sys").joinpath(path),
                    config.curdir.joinpath("kernel").joinpath(patch),
                ],
                check=True,
            )

        with open(guard_file, "wb"):
            pass


def fetch_base_src(config: Config):
    if not config.base_src_dir.exists():
        config.base_src_dir.mkdir(parents=True)
        print("[+] fetching base sources...")
        download_extract(
            f"https://download.freebsd.org/releases/amd64/amd64/{config.freebsd_version}-RELEASE/base.txz",
            config.base_src_dir,
            0,
        )


def compile_kernel(config: Config, kernel_out: Path):
    if config.should_rebuild_kernel():
        proc = subprocess.run(
            ["sysctl", "-n", "hw.ncpu"], check=True, capture_output=True
        )
        ncpu = int(proc.stdout.decode().strip())
        subprocess.run(
            [
                "env",
                f"MAKEOBJDIRPREFIX={config.kernel_obj_dir.absolute()}",
                "make",
                "buildkernel",
                f"KERNCONF={DEFAULT_KERNELCONF}",
                "MODULES_OVERRIDE=pf",
                f"-j{ncpu}",
            ],
            cwd=config.kernel_src_dir,
            check=True,
        )

        shutil.copyfile(
            config.kernel_obj_dir.joinpath(
                str(config.kernel_src_dir.absolute()).lstrip("/")
            )
            .joinpath(f"{DEFAULT_ARCH}.{DEFAULT_ARCH}")
            .joinpath("sys")
            .joinpath(DEFAULT_KERNELCONF)
            .joinpath("kernel"),
            kernel_out,
        )


def jail_name(config: Config):
    return f"{config.freebsd_version.replace('.', '')}{DEFAULT_ARCH}"


def compile_qubes_pkgs(config: Config):
    try:
        subprocess.run([
            "sudo",
            "poudriere",
            "jail",
            "-c",
            "-v",
            f"{config.freebsd_version}-RELEASE",
            "-j",
            jail_name(config),
            "-a",
            DEFAULT_ARCH,
        ], check=True)
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 2:
            raise

    try:
        subprocess.run([
            "sudo",
            "poudriere",
            "ports",
            "-c",
        ], check=True)
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 2:
            raise

    try:
        subprocess.run([
            "sudo",
            "poudriere",
            "ports",
            "-c",
            "-m",
            "null",
            "-M",
            config.curdir.joinpath("pkgs"),
            "-p",
            DEFAULT_POUDRIERE_DEV_PORT,
        ], check=True)
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 2:
            raise

    subprocess.run([
        "sudo",
        "poudriere",
        "bulk",
        "-j",
        jail_name(config),
        "-p",
        "default",
        "-O",
        DEFAULT_POUDRIERE_DEV_PORT
    ] + PKG_ORIGINS, check=True)


def build_rootfs(config: Config, rootfs_out: Path):
    with tempfile.TemporaryDirectory(dir=config.base_dir) as tmpdir:
        subprocess.run(
            [
                "truncate",
                "-s",
                str(config.args.rootfs_size * 1024 * 1024 * 1024),
                rootfs_out,
            ],
            check=True,
        )

        with Mdconfig(rootfs_out) as md:
            proc = subprocess.run(
                [
                    "sudo",
                    "gpart",
                    "show",
                    md.disk,
                ],
                capture_output=True,
                check=False,
            )
            if proc.returncode == 0:
                subprocess.run(
                    [
                        "sudo",
                        "gpart",
                        "destroy",
                        "-F",
                        md.disk,
                    ],
                    check=True,
                )

            subprocess.run(
                [
                    "sudo",
                    "gpart",
                    "create",
                    "-s",
                    "gpt",
                    md.disk,
                ],
                check=True,
            )

            subprocess.run(
                [
                    "sudo",
                    "gpart",
                    "add",
                    "-t",
                    "freebsd-ufs",
                    "-a",
                    "1m",
                    md.disk,
                ],
                check=True,
            )

            partition = f"{md.file}p1"
            subprocess.run(
                [
                    "sudo",
                    "newfs",
                    "-jU",
                    partition,
                ],
                check=True,
            )

            with Mountpoint(Path(partition), Path(tmpdir)):
                subprocess.run(
                    [
                        "sudo",
                        "rsync",
                        "-a",
                        "--xattrs",
                        "--acls",
                        "--perms",
                        "--stats",
                        "--human-readable",
                        str(config.base_src_dir).rstrip("/") + "/",
                        tmpdir,
                    ],
                    check=True,
                )

                subprocess.run(
                    [
                        "sudo",
                        "rsync",
                        "-a",
                        "--xattrs",
                        "--acls",
                        "--perms",
                        "--stats",
                        "--human-readable",
                        str(config.kernel_src_dir).rstrip("/") + "/",
                        Path(tmpdir).joinpath("usr/src"),
                    ],
                    check=True,
                )

                with Mountpoint("tmpfs", Path(tmpdir).joinpath("tmp"), "-t", "tmpfs"):
                    subprocess.run(
                        [
                            "sudo",
                            "install",
                            "-m", "644",
                            config.kernel_obj_dir.joinpath(
                                str(config.kernel_src_dir.absolute()).lstrip("/")
                            )
                                .joinpath(f"{DEFAULT_ARCH}.{DEFAULT_ARCH}")
                                .joinpath("sys")
                                .joinpath(DEFAULT_KERNELCONF)
                                .joinpath("modules")
                                .joinpath(
                                    str(config.kernel_src_dir.absolute()).lstrip("/")
                                )
                                .joinpath("sys/modules/pf/pf.ko"),
                            Path(tmpdir).joinpath("boot/kernel"),
                        ],
                        check=True,
                    )

                    pkg_names = []
                    for origin in PKG_ORIGINS:
                        name = subprocess.check_output([
                            "make",
                            "-C",
                            config.curdir.joinpath("pkgs").joinpath(origin),
                            "-V",
                            "PKGNAME",
                        ]).strip().decode()

                        pkg_names.append(
                            Path(DEFAULT_POUDRIERE_PATH)
                                .joinpath('data/packages')
                                .joinpath(f'{jail_name(config)}-default')
                                .joinpath('All')
                                .joinpath(f'{name}.pkg'))

                    subprocess.run([
                        "sudo",
                        "mkdir",
                        "-p",
                        Path(tmpdir).joinpath('tmp/packages'),
                    ], check=True)

                    subprocess.run([
                        "sudo",
                        "cp",
                    ] + pkg_names + [Path(tmpdir).joinpath('tmp/packages')], check=True)

                    chroot_pkg_names = []
                    for name in pkg_names:
                        chroot_pkg_names.append(Path("/tmp/packages").joinpath(os.path.basename(name)))

                    subprocess.run([
                        "sudo",
                        "pkg",
                        "repo",
                        Path(tmpdir).joinpath("tmp/packages"),
                    ], check=True)

                    subprocess.run([
                        "sudo",
                        "cp",
                        "/etc/resolv.conf",
                        Path(tmpdir).joinpath("etc/resolv.conf"),
                    ], check=True)

                    try:
                        subprocess.run([
                            "sudo",
                            "mkdir",
                            "-p",
                            Path(tmpdir).joinpath("usr/local/etc/pkg/repos"),
                        ], check=True)

                        subprocess.run([
                            "sudo",
                            "tee",
                            Path(tmpdir).joinpath("usr/local/etc/pkg/repos/QubesLocal.conf")
                        ], check=True, input=QUBES_LOCAL_REPO.encode())

                        subprocess.run([
                            "sudo",
                            "pkg",
                            "--chroot",
                            tmpdir,
                            "install",
                            "-y",
                        ] + PKG_ORIGINS,
                            check=True,
                            env=os.environ | {"ASSUME_ALWAYS_YES": "yes"},
                        )
                    finally:
                        subprocess.run([
                            "sudo",
                            "rm",
                            "-rf",
                            Path(tmpdir).joinpath("usr/local/etc/pkg"),
                        ], check=False)

                        subprocess.run([
                            "sudo",
                            "pkg",
                            "update",
                            "-f",
                        ], check=False)

                        subprocess.run([
                            "sudo",
                            "rm",
                            "-f",
                            Path(tmpdir).joinpath("etc/resolv.conf"),
                        ], check=False)

                    subprocess.run([
                        "sudo",
                        "rm",
                        "-rf",
                        Path(tmpdir).joinpath('tmp/packages'),
                    ], check=True)

                # subprocess.run(
                #     [
                #         "sudo",
                #         "rsync",
                #         "-a",
                #         "--xattrs",
                #         "--acls",
                #         "--perms",
                #         "--stats",
                #         "--human-readable",
                #         str(config.curdir.joinpath("deps/qubes-core-qubesdb")).rstrip(
                #             "/"
                #         )
                #         + "/",
                #         Path(tmpdir).joinpath("tmp/qubes-core-qubesdb"),
                #     ],
                #     check=True,
                # )
                #
                # subprocess.run(
                #     [
                #         "sudo",
                #         "rsync",
                #         "-a",
                #         "--xattrs",
                #         "--acls",
                #         "--perms",
                #         "--stats",
                #         "--human-readable",
                #         str(
                #             config.curdir.joinpath("deps/qubes-core-agent-linux")
                #         ).rstrip("/")
                #         + "/",
                #         Path(tmpdir).joinpath("tmp/qubes-core-agent-linux"),
                #     ],
                #     check=True,
                # )
                #
                # subprocess.run(
                #     [
                #         "sudo",
                #         "chroot",
                #         tmpdir,
                #         "/bin/sh",
                #         "-c",
                #         f"cd /tmp/qubes-core-qubesdb/python && python3 setup.py install",
                #     ],
                #     check=True,
                # )
                #
                # subprocess.run(
                #     [
                #         "sudo",
                #         "chroot",
                #         tmpdir,
                #         "/bin/sh",
                #         "-c",
                #         f"cd /tmp/qubes-core-agent-linux && python3 setup.py install --root=/",
                #     ],
                #     check=True,
                # )
                #
                # subprocess.run(
                #     [
                #         "sudo",
                #         "pw",
                #         "-R",
                #         tmpdir,
                #         "groupadd",
                #         "qubes",
                #     ],
                #     check=True,
                # )
                # subprocess.run(
                #     [
                #         "sudo",
                #         "pw",
                #         "-R",
                #         tmpdir,
                #         "useradd",
                #         "-n",
                #         "user",
                #         "-G",
                #         "qubes",
                #         "-m",
                #         "-M",
                #         "700",
                #         "-w",
                #         "no",
                #     ],
                #     check=True,
                # )
                #
                # # quirks
                # subprocess.run(
                #     [
                #         "sudo",
                #         "ln",
                #         "-sf",
                #         "/usr/local/bin/bash",
                #         Path(tmpdir).joinpath("bin/bash"),
                #     ],
                #     check=True,
                # )
                #
                # subprocess.run(
                #     [
                #         "sudo",
                #         "ln",
                #         "-sf",
                #         "/usr/local/bin/Xorg",
                #         Path(tmpdir).joinpath("usr/bin/X"),
                #     ],
                #     check=True,
                # )
                #
                # subprocess.run(
                #     [
                #         "sudo",
                #         "ln",
                #         "-sf",
                #         "/usr/local/bin/xinit",
                #         Path(tmpdir).joinpath("usr/bin/xinit"),
                #     ],
                #     check=True,
                # )
                #
                # subprocess.run(
                #     [
                #         "sudo",
                #         "install",
                #         "-d",
                #         "-m",
                #         "755",
                #         Path(tmpdir).joinpath("etc/X11/xinit"),
                #     ],
                #     check=True,
                # )
                #
                # subprocess.run(
                #     [
                #         "sudo",
                #         "ln",
                #         "-sf",
                #         "/usr/bin/qubes-session",
                #         Path(tmpdir).joinpath("etc/X11/xinit/xinitrc"),
                #     ],
                #     check=True,
                # )
                #
                # subprocess.run(
                #     [
                #         "sudo",
                #         "rsync",
                #         "-a",
                #         "--xattrs",
                #         "--acls",
                #         "--perms",
                #         "--stats",
                #         "--human-readable",
                #         str(config.curdir.joinpath("deps/build-root")).rstrip("/")
                #         + "/",
                #         tmpdir,
                #     ],
                #     check=True,
                # )
                #
                # subprocess.run(
                #     [
                #         "sudo",
                #         "rsync",
                #         "-a",
                #         "--xattrs",
                #         "--acls",
                #         "--perms",
                #         "--copy-links",
                #         "--stats",
                #         "--human-readable",
                #         str(config.curdir.joinpath("files")).rstrip("/") + "/",
                #         tmpdir,
                #     ],
                #     check=True,
                # )
                #
                # for pair, patterns in MAP_OWNERS.items():
                #     for pattern in patterns:
                #         path = str(Path(tmpdir).joinpath(pattern.lstrip("/")))
                #         subprocess.run(
                #             [
                #                 "sudo",
                #                 "sh",
                #                 "-c",
                #                 f"chown {pair} {path}",
                #             ],
                #             check=True,
                #         )
                #
                # subprocess.run([
                #     "sudo",
                #     "rm",
                #     "-rf",
                #     Path(tmpdir).joinpath("tmp"),
                # ])
                # subprocess.run([
                #     "sudo",
                #     "install",
                #     "-d",
                #     "-o",
                #     "root",
                #     "-g",
                #     "wheel",
                #     Path(tmpdir).joinpath("var/lib/qubes"),
                #     Path(tmpdir).joinpath("tmp"),
                #     Path(tmpdir).joinpath("rw"),
                # ])

            # subprocess.run(
            #     ["sudo", "find", ".", "-type", "l", "-exec", "touch", "--date", str(REPRODUCIBLE_EPOCH), "--no-dereference", "{}", ";"],
            #     check=True,
            #     cwd=str(part_dir),
            # )
            #
            # subprocess.run(
            #     ["sudo", "find", ".", "-exec", "touch", "--date", str(REPRODUCIBLE_EPOCH), "{}", ";"],
            #     check=True,
            #     cwd=str(part_dir),
            # )
            #


# def checksum(config: Config, ramdisk_out: Path, rootfs_out: Path, create_file: bool):
#     if create_file:
#         print("[+] creating SHA256SUM")
#         with open("SHA256SUM", "wb") as fp:
#             subprocess.run([
#                 "sha256sum",
#                 rootfs_out,
#                 ramdisk_out,
#                 config.android_kernel_dir.joinpath("out/kernel_x86_64_qubes/dist/bzImage"),
#             ], stdout=fp, check=True)
#     elif os.path.exists("SHA256SUM"):
#         print("[+] sha256 checksum")
#         subprocess.run([
#             "sha256sum",
#             "-c",
#             "SHA256SUM",
#         ], check=True)
#


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--rebuild-kernel", help="Force rebuilding the kernel", action="store_true"
    )
    parser.add_argument(
        "--rebuild-deps",
        help="Force rebuilding Qubes dependencies (vchan, qubesdb, etc.)",
        action="store_true",
    )
    parser.add_argument("--force", action="store_true")
    parser.add_argument(
        "--compile-only",
        action="store_true",
        help="Use during development, speeds up building this",
    )
    parser.add_argument(
        "--compile-deps-only",
        action="store_true",
        help="Use during development, speeds up building stuff under deps/",
    )
    parser.add_argument(
        "--compile-kernel-only",
        action="store_true",
        help="Use during development, only compile the kernel",
    )
    parser.add_argument(
        "--freebsd-version",
        default="15.1",
        help="FreeBSD version",
    )
    parser.add_argument(
        "--lldb",
        action="store_true",
        help="Use during development, setup lldb-server on target Android device",
    )
    parser.add_argument(
        "--create-sha256sum",
        action="store_true",
        help="Calculate sha256 sums and save to SHA256SUM file. It overwrites the file if exists.",
    )
    parser.add_argument(
        "--check-sha256sum",
        action="store_true",
        help="Check SHA256SUM file against compiled artifacts",
    )
    parser.add_argument(
        "--rootfs-size",
        type=int,
        default=10,
        help="Size in GiB of the root filesystem",
    )
    parser.add_argument(
        "base_dir", help="Directory to cache all downloaded dependencies."
    )
    parser.add_argument("image_out", help="Output rootfs image")
    parser.add_argument("kernel_out", help="Output kernel")

    args = parser.parse_args()

    base_dir = Path(args.base_dir)
    image_out = Path(args.image_out)
    kernel_out = Path(args.kernel_out)
    if args.force == False and args.compile_only == False and args.compile_deps_only:
        if image_out.exists() == True:
            print(
                f"[ERROR] Refusing to overwrite existing image at: {image_out}",
                file=sys.stderr,
            )
            return 1
        if kernel_out.exists() == True:
            print(
                f"[ERROR] Refusing to overwrite existing ramdisk at: {kernel_out}",
                file=sys.stderr,
            )
            return 1

    base_dir.mkdir(parents=True, exist_ok=True)

    config = Config(args, base_dir)

    if not (args.compile_only or args.compile_deps_only or args.compile_kernel_only):
        fetch_kernel_src(config)
        fetch_base_src(config)
        compile_kernel(config, kernel_out)
        compile_qubes_pkgs(config)

    if args.compile_kernel_only:
        fetch_kernel_src(config)
        compile_kernel(config, kernel_out)

    if args.compile_deps_only:
        compile_qubes_pkgs(config)

    if not (args.compile_only or args.compile_deps_only or args.compile_kernel_only):
        build_rootfs(
            config,
            image_out,
        )
        # if args.check_sha256sum:
        #     checksum(config, kernel_out, image_out, args.create_sha256sum)


if __name__ == "__main__":
    sys.exit(main())
