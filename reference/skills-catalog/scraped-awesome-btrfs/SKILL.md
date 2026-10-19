---
name: awesome-btrfs
description: Essência otimizada do repositório boredsquirrel/awesome-btrfs para raciocínio ágil com Google Gemini / Antigravity com economia de tokens.
---

# AWESOME-BTRFS - Extrato de Engenharia de IA

> **Token Economy Metrics:**
> - Tokens Brutos Originais: ~2,621
> - Tokens Compactados Otimizados: ~1,522
> - Redução de Tokens: **41.9% economizados**
> - Otimizado para: Google Gemini Pro & Antigravity IDE

---

## Arquivo de Referência: `README.md`

# Collection of BTRFS tools

Content
- [Backups and Snapshots](#backups--snapshots)
- [Small CLI tools](#small-cli-tools)
- [Partition managers](#partition-managers)
- [Data recovery](#data-recovery) 🚧 (incomplete)
- [Programming: BTRFS bindings](#btrfs-bindings)

## General
### [BTRFS CLI Interface](https://btrfs.readthedocs.io/en/latest/index.html)
- [Fedora Magazine](https://fedoramagazine.org/working-with-btrfs-snapshots/)
- [Arch Wiki](https://wiki.archlinux.org/title/Btrfs)
- [Debian Wiki](https://wiki.debianforum.de/Btrfs)

### [btrfs-progs](https://github.com/kdave/btrfs-progs)
official userpace utilities

### [BTRFS Assistant](https://gitlab.com/btrfs-assistant/btrfs-assistant)
Tool for doing many BTRFS actions graphically

It requires `snapper` and offers a GUI for it.

### [btrfs maintenance](https://github.com/kdave/btrfsmaintenance)
> This is a set of scripts supplementing the btrfs filesystem and aims to automate a few maintenance tasks. This means the scrub, balance, trim or defragmentation.
> 
> Each of the tasks can be turned on/off and configured independently. The default config values were selected to fit the default installation profile with btrfs on the root filesystem.
>
> Overall tuning of the default values should give a good balance between effects of the tasks and low impact of other work on the system. If this does not fit your needs, please adjust the settings.

### [butter-manager](https://github.com/egara/buttermanager)
> Tool for managing snapshots, balancing filesystems and upgrading the system safetly.

## Backups & Snapshots
### [btrbk](https://digint.ch/btrbk/)
- [Code](https://github.com/digint/btrbk)
- [CalculateLinux Wiki](https://wiki.calculate-linux.org/btrbk)
- [FAQ](https://digint.ch/btrbk/doc/faq.html)

Backup utility using BTRFS

### [Snapper](http://snapper.io)
General system snapshot utility with BTRFS support, used in OpenSUSE Tumbleweed by default. There are also [plugins for Fedoras dnf](https://fedoramagazine.org/make-use-of-btrfs-snapshots-to-upgrade-fedora-linux-with-easy-fallback/) and for [Arch pacman](https://www.dwarmstrong.org/btrfs-snapshots-rollbacks).

- [ArchWiki](https://wiki.archlinux.org/title/Snapper)
- [OpenSUSE Docs](https://doc.opensuse.org/documentation/leap/reference/html/book-reference/cha-snapper.html)
- [RedHat Docs](https://access.redhat.com/documentation/en-us/red_hat_enterprise_linux/7/html/storage_administration_guide/ch-snapper)
- [OpenSUSE](https://doc.opensuse.org/documentation/leap/reference/html/book-reference/cha-snapper.html) [\[DE\]](https://de.opensuse.org/openSUSE:Snapper_Tutorial)
- [SUSE Enterprise Linux](https://documentation.suse.com/sles/15-SP5/html/SLES-all/cha-snapper.html) [\[DE\]](https://documentation.suse.com/de-de/sles/15-SP3/html/SLES-all/cha-snapper.html)

### [Timeshift](https://github.com/linuxmint/timeshift)
> System restore tool for Linux. Creates filesystem snapshots using rsync+hardlinks, or BTRFS snapshots. Supports scheduled snapshots, multiple backup levels, and exclude filters. Snapshots can be restored while system is running or from Live CD/USB. 

Currently maintained by LinuxMint, even though they dont use BTRFS by default, it works better there.

- [ArchWiki](https://wiki.archlinux.org/title/Timeshift)
- [Debian Wiki](https://wiki.debian.org/timeshift)
- [thelinuxcode](https://thelinuxcode.com/timeshift-backup-tutorial/)
- [linuxconfig](https://linuxconfig.org/how-to-create-incremental-system-backups-with-timeshift-on-linux)
- [Mir Rahed Uddin's Guide](https://dev.to/rahedmir/how-to-use-timeshift-from-command-line-in-linux-1l9b)
- [Its FOSS Guide](https://itsfoss.com/backup-restore-linux-timeshift/)
- [\[DE\] Linuxcommunity Guide](https://www.linux-community.de/ausgaben/linuxuser/2019/06/zeitsprung)

### [Butter](https://github.com/zhangyuannie/butter)
A GTK Snapshot tool for BTRFS

Stable versions:
- [Fedora COPR repo](https://copr.fedorainfracloud.org/coprs/zhangyuannie/butter)

Development versions:
- [Fedora COPR repo](https://copr.fedorainfracloud.org/coprs/zhangyuannie/butter-git)
- [Arch AUR package](https://aur.archlinux.org/packages/butter-git)

### [libtuikit / transactional-update](https://github.com/openSUSE/transactional-update)
Used in OpenSUSE microOS and the Desktop variants.

> provides an application and library to update a Linux operating system in a transactional way, i.e. the update will be performed in the background while the system continues running as it is. Only if the update was the successful as a whole the system will boot into the new snapshot.

Available as a library for other distros.

### [Yet Another BTRFS Snapshotter](https://github.com/hirak99/yabsnap)

> Alternatives don't supports customized of snapshot location, (e.g. Arch recommended layout). Adhering to such layouts, and rolling back using them, sometime involve non-obvious workarounds. The motivation for yabsnap was to create a simpler, hackable and customizable snapshot system.

### btrfs-autosnap
There are 2 separate projects with that name
- [shell script for automating and deleting snapshots](https://github.com/snoopy3476/btrfs-autosnap)
- [Arch pacman hook](https://github.com/vaminakov/btrfs-autosnap/) ([AUR package](https://aur.archlinux.org/packages/btrfs-autosnap/))

### [grub-btrfs](https://github.com/Antynea/grub-btrfs)
Set BTRFS snapshots as boot options

- [installation](https://github.com/Antynea/grub-btrfs?tab=readme-ov-file#%EF%B8%8F-installation) ([outdated Fedora COPR](https://copr.fedorainfracloud.org/coprs/kylegospo/grub-btrfs/))
- [Debian guide](https://medium.com/@inatagan/installing-debian-with-btrfs-snapper-backups-and-grub-btrfs-27212644175f)
- [Ubuntu guide](https://www.lorenzobettini.it/2022/10/timeshift-and-grub-btrfs-in-ubuntu/)
- [blog post](https://www.lorenzobettini.it/2022/07/timeshift-and-grub-btrfs-in-linux-arch)

### [btrfs-sxbackup](https://github.com/masc3d/btrfs-sxbackup)
> Incremental btrfs snapshot backups with push/pull support via SSH 

## S

... [Conteúdo excedente compactado para economia de tokens] ...

---
## Arquivo de Referência: `images/README.md`

Screenshots of BTRFS tools
