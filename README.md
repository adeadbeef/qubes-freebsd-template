# qubes-freebsd-template

Build a FreeBSD template for [Qubes OS](https://www.qubes-os.org/).

A FreeBSD system that boots as a Xen guest in PVH mode, integrating everything one would expect: qrexec, QubesDB, the GUI agent (original Xorg driver reused), vchan (file copying, clipboard), and networking.

> Status: work in progress. Targets FreeBSD 15.1 on amd64.

## Features

|feature|state|caveats/notes|
|--|---|---|
|graphics|seems to be working|reuse most of Qubes OS Xorg video driver; cursor icons do change correctly when you over objects|
|file copy|should be working||
|clipboard|should be working||
|networking|should be working||
|RPCs|mostly implemented|FreeBSD kernel doesn't implement USBIP, so USB attach doesn't work|
|AppVM model|seems to be working|reused most of Linux code|
|firewall|basic|Implemented with simple PF rules; it doesn't have the level of security the Linux nftables has, yet|
|memory ballooing|should be working||

## What it builds

- A patched FreeBSD kernel (`kernel/QUBES` config): bug fixes that I will upstream soon;
- The Qubes integration as FreeBSD ports (`pkgs/`): built from the upstream Qubes components using the FreeBSD ports platform, located under `deps/`

*Note*: I am currently migrating the integration code into FreeBSD ports. Migration is a work in progress.

The output is a bootable **rootfs image** plus a **kernel**.

## Most interesting side-quest in this project: fixing kernel bugs

I started this project because I host a public FreeBSD system, and I developed a [jails controller](https://github.com/yanmarques/jails-controller) to implement GitOps in FreeBSD jails. It works great. But development and testing from a Linux qube is not great. Then I thought: it shouldn't be too hard to integrate FreeBSD into Qubes OS, right? It actually isn't. I did it. The integration code is minimal; most of the Linux integration code from Qubes OS can be reused. Userspace was fine. The Xen subsystem in the FreeBSD kernel was not: it was just filled with race conditions and other delicious bugs. When I faced the first kernel panic, I did not believe it was the kernel at fault, but something in my integration code was causing it. Of course, I'm the problem. It turns out the Xen implementation was "borrowed" from the Linux one, poorly, unfortunately. It took a month to fix all the kernel bugs, which started with me just trying to understand what the hell this "evtchn" does; figuring out a fast way to test kernel changes; to finally be able to fix all the bugs (that I could find!).

It was a great learning experience, and I had a lot of fun!

## Requirements

- You must have a FreeBSD build host matching the target architecture (amd64).
- [`poudriere`](https://github.com/freebsd/poudriere) for building the ports.
- `python3`, `rsync`, and `sudo`/`mdconfig` privileges (used to attach the rootfs image).

`install-deps.sh` installs `python3` and `rsync`; poudriere must be set up separately.

## Build

```sh
git clone --recursive https://github.com/adeadbeef/qubes-freebsd-template.git
cd qubes-freebsd-template

./install-deps.sh

# build.py <base_dir> <image_out> <kernel_out>
#   base_dir   cache for downloaded sources and build artifacts
#   image_out  output rootfs image
#   kernel_out output kernel
sudo python3 build.py ./build-cache freebsd-rootfs.img kernel
```

## License

BSD 2-Clause. See [LICENSE](LICENSE).
