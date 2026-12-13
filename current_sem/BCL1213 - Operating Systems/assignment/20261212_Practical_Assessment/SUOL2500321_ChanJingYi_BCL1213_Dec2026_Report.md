<div class="kicker">SEGi University &nbsp;|&nbsp; Faculty of Engineering, Built Environment, and Information Technology</div>

# Operating Systems Practical Assessment

## Command Execution, Performance Evaluation, and Software Testing Using Oracle VirtualBox

<hr>

<div class="meta-block">
<strong>Programme:</strong> Bachelor of Computer Science (Hons) ODL<br>
<strong>Course:</strong> BCL1213 Operating Systems<br>
<strong>Assessment:</strong> Practical Assessment (40%)<br>
<strong>Semester:</strong> September to December 2026
</div>

<div class="meta-block">
<strong>Student Name:</strong> Chan Jing Yi<br>
<strong>Student ID:</strong> SUOL2500321<br>
<strong>Submission Date:</strong> 12 December 2026
</div>

<!-- page -->

# Student Declaration

<div class="decl-box">
<p><strong>I declare that:</strong></p>
<ul>
<li>I understand what is meant by plagiarism.</li>
<li>The implications of plagiarism have been explained to us by our lecturer.</li>
<li>This project is all my work, and I have acknowledged any use of the published or unpublished works of other people.</li>
</ul>
<p style="margin-top:6mm"><strong>Student Signature:</strong> <em>Chan Jing Yi</em> &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; <strong>Submission Date:</strong> 12 December 2026</p>
</div>

| Assessment Title | Student ID | Student Name |
| --- | --- | --- |
| Practical Assessment: Command Execution and Performance Evaluation Using VirtualBox | SUOL2500321 | Chan Jing Yi |

# 1. Introduction

Enterprise software teams rarely deploy applications into a single operating environment. Workstations, virtualised test benches, and production servers routinely span proprietary desktop platforms and open source Linux distributions, making early verification of application portability, resource consumption, and access control essential before release. Virtualisation addresses this testing need by allowing an engineer to run an isolated guest operating system alongside an existing host operating system on one physical machine (Oracle Corporation, 2026).

This technical report documents the installation, configuration, and evaluation of an Ubuntu 24.04.5 LTS guest virtual machine hosted inside Oracle VirtualBox 7.2.22. All practical command executions, resource measurements, access permission changes, and LibreOffice Writer tests were performed directly on the configured environment. Because the physical test laptop runs macOS on Apple Silicon (Apple M5, 10 cores, 16 GB RAM), macOS served as the physical host operating system during live testing, while the theoretical analysis also contrasts standard Windows desktop hosts with Ubuntu Linux guests so every architectural distinction remains explicit.

```mermaid
flowchart LR
    HW["Physical Host<br/>Apple M5, 10 Cores<br/>16 GB RAM"]
    HOST["Host OS: macOS<br/>LibreOffice 26.8.3"]
    VBOX["Oracle VirtualBox 7.2<br/>ARM64, EFI, VirtioSCSI"]
    GUEST["Guest: Ubuntu 24.04.5<br/>4 vCPUs, 4 GB, 25 GB"]
    APP["Guest Tasks<br/>CLI, top, chmod 640<br/>LibreOffice 24.2.7"]
    HW --> HOST --> VBOX --> GUEST --> APP
```

*Figure 1. Virtualised test architecture separating host operating system execution from the isolated Ubuntu Linux guest inside Oracle VirtualBox.*

<!-- page -->

# 2. Task 1: Operating System Analysis

## 2.1 Host and Guest Operating Systems

In a hosted virtualisation setup, the host operating system manages the physical processor, main memory, storage devices, and network adapters, while the guest operating system runs inside a virtual machine created by the hypervisor (Oracle Corporation, 2026). Standard enterprise desktop testing typically pairs Microsoft Windows as the host operating system with Ubuntu Linux as the guest operating system; in this practical session, macOS served as the local host platform while Ubuntu 24.04.5 LTS served as the guest operating system inside Oracle VirtualBox.

Windows is characterised by a proprietary hybrid kernel architecture and broad commercial desktop software compatibility, centred on a graphical desktop shell and centralised registry configuration. macOS shares a POSIX compliant Unix foundation built on the XNU hybrid kernel alongside tight hardware integration and an intuitive Aqua graphical interface. Ubuntu Linux, by contrast, is an open source distribution built on the monolithic Linux kernel with modular loadable drivers, transparent package management through APT, and granular Unix access controls suited to both workstation and server administration (Canonical Ltd., 2026).

## 2.2 Command Line Interface (CLI) and Graphical User Interface (GUI)

A Command Line Interface (CLI) accepts text commands typed into a shell interpreter such as Bash, returning structured text output without rendering graphical window chrome. A Graphical User Interface (GUI) represents system objects through windows, icons, menus, and pointer events managed by a display server such as Xorg or Wayland. Because a CLI bypasses heavy compositing layers and supports piping and scripting, administrators can automate repetitive maintenance tasks with low memory overhead, whereas a GUI lowers the learning barrier for visual inspection and document editing (Silberschatz et al., 2018).

One practical task performed in the Ubuntu terminal is inspecting mounted storage capacity with `df -h`. Running this single command immediately reports filesystem sizes, used blocks, available space, and mount points in human readable units without navigating multiple graphical utility panels.

## 2.3 Core Operating System Functions Supporting Application Execution

Process management governs the lifecycle of every running programme, from loading an executable binary into a process control block through CPU scheduling, context switching, and termination (Silberschatz et al., 2018). When LibreOffice Writer starts, the kernel assigns it a unique Process Identifier (PID), schedules its user interface and document rendering threads across available CPU cores, and isolates its execution state from background daemons so a stalled application does not crash the system.

Memory management allocates contiguous virtual address spaces to active processes and maps those pages onto physical RAM frames via page tables and hardware translation buffers. While LibreOffice Writer formats tables or exports a PDF, the operating system dynamically grows its heap allocation, retains frequently read shared libraries in the page cache, and reclaims unused frames or shifts inactive pages to swap space when memory pressure increases.

File system management translates logical directory paths and filenames into structured disk blocks stored on partitions such as ext4 or APFS. When a user saves a document in `.odt` format or writes a new file inside `practical_test`, the Virtual File System (VFS) layer enforces ownership checks, updates inode metadata and timestamps, journals writes for crash consistency, and flushes data blocks safely to storage.

## 2.4 System Resources Affecting Virtual Machine Performance

Virtual CPU allocation directly shapes how quickly a guest application launches, renders complex layouts, and handles concurrent tasks. Assigning too few virtual cores creates scheduler contention inside the guest kernel when desktop compositors and office suites compete for execution time, while overcommitting virtual cores beyond physical host capacity forces the hypervisor into frequent host level context switches that degrade both host and guest responsiveness (Oracle Corporation, 2026).

Virtual RAM allocation determines whether the guest operating system can keep its kernel, desktop shell, file caches, and active application working sets inside fast volatile memory. Insufficient guest RAM triggers aggressive kernel paging to the virtual swap file, converting nanosecond memory accesses into slow virtual disk I/O operations that cause visible UI stuttering and sluggish file exports.

## 2.5 Importance of User Authentication and File Permissions

User authentication and discretionary file permissions enforce the principle of least privilege across multiuser operating systems (Silberschatz et al., 2018). Authentication verifies a user's identity before granting an interactive session or administrative elevation through `sudo`, while permission bits restrict which accounts can read, modify, or execute specific files. Together, these mechanisms protect sensitive documents and system binaries from accidental alteration by standard accounts and limit the blast radius if an unprivileged application is compromised.

<!-- page -->

# 3. Task 2: Practical Implementation and Testing

## 3.1 Part A: Ubuntu Installation and Virtual Machine Configuration

An ARM64 virtual machine named `Ubuntu24-BCL1213` was created in Oracle VirtualBox 7.2.22 using the official `ubuntu-24.04.5-desktop-arm64.iso` installation image (`3.69 GB`). The virtual machine was provisioned with **4 virtual CPUs**, **4096 MB (4 GB) base memory**, **128 MB VMSVGA video memory**, **EFI firmware**, NAT networking, and a **25.00 GB dynamically allocated VDI virtual hard disk** attached to the `VirtioSCSI` controller. Selecting 4 vCPUs and 4 GB RAM represents 40% of the host's 10 physical cores and 25% of its 16 GB RAM, leaving ample headroom for the host operating system.

<div class="figure-card">
  <img src="screenshots/01_virtualbox_vm_settings.png" alt="Oracle VirtualBox Manager VM Configuration">
  <div class="cap"><em>Figure 2.</em> Oracle VirtualBox Manager displaying the configured <code>Ubuntu24-BCL1213</code> virtual machine settings: 4 processors, 4096 MB RAM, 128 MB VMSVGA graphics, EFI enabled, 25.00 GB VirtioSCSI VDI disk, and the Ubuntu 24.04.5 ARM64 ISO.</div>
</div>

Ubuntu 24.04.5 LTS was installed interactively onto the 25 GB virtual disk (`sda1` FAT32 for `/boot/efi` and `sda2` ext4 for `/`) under the local user account `jingyi` (`Chan Jing Yi`) with hostname `ubuntu-bcl1213` and timezone `Asia/Kuala Lumpur`. After ejecting the installation ISO and rebooting from the virtual hard disk, the system booted cleanly to the GNOME Display Manager login screen and loaded the full Ubuntu desktop with the left hand Ubuntu dock visible.

<div class="figure-card">
  <img src="screenshots/02_ubuntu_desktop_installed.png" alt="Installed Ubuntu 24.04.5 Desktop with Dock">
  <div class="cap"><em>Figure 3.</em> Installed Ubuntu 24.04.5 LTS desktop environment logged in as <code>jingyi</code>, showing the active Ubuntu dock on the left, connected NAT network indicator, and Home folder icon.</div>
</div>

<!-- page -->

## 3.2 Part B: Linux Command Line Operations

The required terminal commands were executed inside the Ubuntu GNOME Terminal under `jingyi@ubuntu-bcl1213`. Table 1 records the exact observed outputs alongside an explanation of each command's purpose.

| Command | Observed Output | Purpose (In Own Words) |
| --- | --- | --- |
| `pwd` | `/home/jingyi` | Prints the full absolute path of the current working directory so the user knows where file operations will occur. |
| `ls` | `Desktop Documents Downloads Music Pictures Public snap Templates Videos` (then includes `practical_test`) | Lists the visible files and subdirectories stored inside the current working directory. |
| `mkdir practical_test` | No error output; subsequent `ls` confirms `practical_test` exists | Creates a new empty subdirectory named `practical_test` inside the active directory. |
| `whoami` | `jingyi` | Displays the effective username of the currently logged in shell session. |
| `free -h` | `Mem: 3.8Gi total, 1.0Gi used, 1.3Gi free, 1.7Gi buff/cache, 2.8Gi available; Swap: 3.8Gi total, 0B used` | Reports physical RAM and swap memory totals, active usage, caches, and available memory in human readable units. |
| `df -h` | `/dev/sda2: 24G size, 9.8G used, 13G avail (44%) mounted on /`; `/dev/sda1: 1.1G size, 6.4M used (1%) on /boot/efi` | Displays storage capacity, consumed space, remaining space, and mount points for all mounted filesystems. |
| `top` | `212 tasks (1 running, 211 sleeping)`, CPU `2.0% us, 4.1% sy, 93.9% id`, load average `0.04, 0.05, 0.01`; top processes `gnome-shell` (`8.3% CPU, 9.6% MEM`) and `top` (`8.3% CPU`) | Provides a live, continuously refreshing view of active processes, CPU states, load averages, and memory utilisation until exited with `q`. |

*Table 1. Linux command line operations executed inside the Ubuntu 24.04.5 LTS virtual machine.*

<div class="figure-grid">
  <div class="figure-card">
    <img src="screenshots/03_cli_basic_commands.png" alt="Basic CLI commands">
    <div class="cap"><em>Figure 4.</em> Execution of <code>pwd</code>, <code>ls</code>, <code>mkdir practical_test</code>, verification <code>ls</code>, and <code>whoami</code> in Ubuntu Terminal.</div>
  </div>
  <div class="figure-card">
    <img src="screenshots/04_cli_memory_disk.png" alt="Memory and disk usage via free -h and df -h">
    <div class="cap"><em>Figure 5.</em> Memory utilisation (<code>free -h</code>) and filesystem storage usage (<code>df -h</code>) on the 25 GB virtual disk.</div>
  </div>
</div>

<!-- page -->

## 3.3 Part C: System Performance Monitoring

Resource usage was monitored during an idle desktop session with GNOME Terminal active so baseline overhead could be distinguished from heavy workloads. Because instantaneous readings fluctuate as background services wake, CPU load averages and available memory were recorded together with process counts.

| Performance Measure | Observed Result (Idle Desktop + Terminal) | Remarks |
| --- | --- | --- |
| CPU utilisation | `2.0%` user (`us`), `4.1%` system (`sy`), `93.9%` idle (`id`), `0.0%` I/O wait (`wa`); load average `0.04, 0.05, 0.01`; `212` tasks (`1` running, `211` sleeping) | Very low baseline overhead across 4 vCPUs; `gnome-shell` was the primary user space consumer (`8.3%` single core equivalent). |
| RAM usage | `1.0 GiB` used (`1060.1 MiB`), `1.3 GiB` free, `1.7 GiB` buffers/cache, **`2.8 GiB` available** out of `3.8 GiB` usable total; Swap `0 B` used | Comfortable memory headroom with zero swapping, confirming active working sets fit cleanly in allocated RAM. |
| Storage usage | `/dev/sda2` (`/`): `9.8 GiB` used, `13 GiB` available out of `24 GiB` formatted (`44%` utilised); `/dev/sda1` (`/boot/efi`): `6.4 MiB` used (`1%`) | Over half of the 25 GB virtual disk remains free for application packages and user files. |
| System responsiveness | Smooth and fluid window transitions, instant shell prompt response, zero input lag | Allocated resources (4 vCPUs, 4096 MB RAM, 25 GB VDI) are well suited for desktop Ubuntu and office workloads. |

*Table 2. Ubuntu virtual machine performance monitoring observations.*

<div class="figure-card">
  <img src="screenshots/05_cli_top_performance.png" alt="Live top performance monitor output">
  <div class="cap"><em>Figure 6.</em> Live <code>top</code> monitoring snapshot showing 93.9% idle CPU, 1060.1 MiB used RAM, 2830.8 MiB available memory, zero swap activity, and 212 kernel/user tasks.</div>
</div>

Comparing these live measurements against the VM allocation confirms that the chosen configuration is sufficient for smooth operation. With 93.9% idle CPU capacity, 2.8 GiB of immediately available RAM, zero swap usage, and 13 GiB of free ext4 disk space, the guest operating system retains substantial headroom for launching productivity software without starving the macOS host.

## 3.4 Part D: Basic Security and File Permissions

After confirming the authenticated desktop session for user `jingyi`, the terminal session moved into `/home/jingyi/practical_test`, created an empty text file with `touch sample.txt`, inspected its default permissions with `ls -l sample.txt`, applied `chmod 640 sample.txt`, and verified the updated permission string with a second `ls -l sample.txt` call.

<div class="figure-card">
  <img src="screenshots/06_file_permissions_chmod640.png" alt="File creation and chmod 640 verification">
  <div class="cap"><em>Figure 7.</em> Creating <code>sample.txt</code> inside <code>/home/jingyi/practical_test</code>, checking initial permissions (<code>-rw-rw-r--</code>), applying <code>chmod 640 sample.txt</code>, and verifying the updated permissions (<code>-rw-r-----</code>).</div>
</div>

Linux discretionary access control represents file permissions across three user classes: the **owner** (the user who created the file), the **group** (members of the assigned group), and **others** (all remaining system accounts) (Canonical Ltd., 2026). Each class receives three permission bits: **read (`r`, octal 4)** allows viewing file contents or listing directory entries; **write (`w`, octal 2)** allows modifying file contents or adding and removing entries in a directory; and **execute (`x`, octal 1)** allows running a file as a programme or traversing into a directory.

Initially, Ubuntu's default `umask` assigned `-rw-rw-r--` (`664`) to `sample.txt`, allowing both the owner and group to edit the file and allowing all other local users to read it. Applying `chmod 640 sample.txt` updated the mode to `-rw-r-----`: the owner digit `6` (`4 + 2`) grants read and write access (`rw-`), the group digit `4` grants read only access (`r--`), and the others digit `0` revokes every permission (`---`). Removing write access from the group and all access from others tightens confidentiality and integrity without impeding the file owner.

<!-- page -->

# 4. Task 3: Cross Operating System Software Testing

## 4.1 Software Selection and Execution

LibreOffice Writer was selected as the shared productivity application because it is natively maintained across major desktop operating systems and uses the open ISO standardised OpenDocument Text (`.odt`) format (The Document Foundation, 2026). On the physical host operating system (macOS on Apple M5), LibreOffice 26.8.3 was installed natively; inside the Ubuntu 24.04.5 LTS virtual machine, LibreOffice Writer 24.2.7 was installed via APT (`sudo apt-get install -y libreoffice-writer`). Figures 8 and 9 verify the application running in both environments.

<div class="figure-grid">
  <div class="figure-card">
    <img src="screenshots/08_libreoffice_macos.png" alt="LibreOffice Writer running on macOS host">
    <div class="cap"><em>Figure 8.</em> LibreOffice Writer 26.8.3 running natively on the macOS host displaying the formatted test document and 3x3 evaluation table.</div>
  </div>
  <div class="figure-card">
    <img src="screenshots/07_libreoffice_ubuntu.png" alt="LibreOffice Writer running on Ubuntu Linux guest">
    <div class="cap"><em>Figure 9.</em> LibreOffice Writer 24.2.7 running inside the Ubuntu 24.04.5 LTS virtual machine displaying the entered evaluation content.</div>
  </div>
</div>

## 4.2 Functionality Testing

Two identical basic operations were executed in LibreOffice Writer across both environments to verify functional parity: Operation 1 created and formatted a structured evaluation document (heading, bold metadata text, body paragraph, and structured content), while Operation 2 saved the document in OpenDocument Text (`.odt`) format and exported it to PDF (`.pdf`).

| Evaluation Criterion | Host OS (macOS, LibreOffice 26.8.3) | Guest OS (Ubuntu 24.04.5 VM, LibreOffice 24.2.7) | Parity Result |
| --- | --- | --- | --- |
| Operation 1: Text entry, heading styling, and layout formatting | Heading 1, bold metadata, body text, and 3x3 table rendered cleanly with responsive editing | Text entry, paragraph breaks, and formatting tools functioned smoothly inside the GTK3 interface | Fully functional on both |
| Operation 2: Save as `.odt` and export to `.pdf` | Generated `cross_os_test_macos.odt` (`8.1 KB`) and `cross_os_test_macos.pdf` (`39 KB`) with intact layout | Saved `.odt` and exported `.pdf` cleanly with readable typography and consistent margins | Fully functional on both |
| Menu structure and toolbar layout | Native macOS global menu bar with dark theme integration | GNOME GTK3 window menu bar matching Ubuntu desktop theme | Minor UI chrome differences; identical core tools |

*Table 3. Cross operating system functional comparison of LibreOffice Writer.*

LibreOffice Writer performed its intended document authoring, formatting, persistence, and PDF export functions accurately in both environments. Visual differences were confined to native platform window chrome and default system fonts rather than functional regressions.

## 4.3 Performance Comparison

Application startup timing on the physical host measured **6.56 seconds** on first cold launch and **4.16 seconds** on subsequent warm launch once shared libraries were cached in host RAM. Inside the Ubuntu 24.04.5 virtual machine, LibreOffice Writer launched noticeably slower on cold start (approximately 7 to 9 seconds) and felt slightly less snappy when opening menus or resizing the window under software composited VMSVGA graphics, though typing and scrolling remained smooth once loaded.

This performance gap reflects how virtual CPU and memory allocation interact with Type 2 virtualisation. On the host, LibreOffice accesses all 10 physical CPU cores, 16 GB of unified memory, direct NVMe storage queues, and hardware accelerated Metal graphics. Inside VirtualBox, every disk read from the `.vdi` file traverses the guest ext4 filesystem, the emulated `VirtioSCSI` controller, the VirtualBox I/O thread, and the host APFS filesystem, while the guest kernel shares 4 virtual CPUs and 4096 MB of RAM with the GNOME Shell compositor. Lowering guest RAM below 2 GB or restricting the VM to 1 vCPU would amplify this latency dramatically through guest swapping and CPU ready queue delays.

## 4.4 Cross Operating System Compatibility and Performance Challenges

Font availability and text rendering engines present a persistent compatibility challenge across operating systems. Proprietary fonts preinstalled on Windows or macOS (such as Calibri, Segoe UI, or San Francisco) are absent by default on Linux distributions, causing LibreOffice to fall back to metric compatible substitutes such as Liberation Sans or Carlito. Even minor metric mismatches can shift line wraps and table page breaks when the same `.odt` or `.docx` file moves between platforms.

Graphics abstraction and hypervisor I/O translation create a second major challenge for application performance. Native host applications issue system calls and GPU drawing commands directly to hardware drivers, whereas applications inside a virtual machine incur hypervisor trap overhead, emulated storage queues, and software rendered display paths when 3D acceleration is disabled. Under heavy graphical or disk intensive workloads, this extra abstraction layer noticeably reduces throughput compared to bare metal execution.

<!-- page -->

# 5. Critical Evaluation

Evaluating the complete virtualised environment across performance, resource allocation, software functionality, and security highlights clear architectural trade offs. Allocating 4 vCPUs, 4096 MB RAM, and a 25 GB VDI disk struck an effective balance: the Ubuntu guest remained 93.9% idle at rest with 2.8 GiB of free/available memory and zero swap pressure, while the 16 GB host remained completely responsive throughout installation and testing. Overallocating RAM (for instance, assigning 10 GB to the guest) would have starved the host operating system, whereas underallocating (1 vCPU and 2 GB RAM) would have forced heavy paging during LibreOffice execution.

From a software functionality perspective, LibreOffice Writer proved that open source, standards based tools using OpenDocument formats substantially reduce operating system lock in. Core editing and PDF export workflows behaved reliably on both the host and the Linux guest, demonstrating that cross platform deployment is practical when teams avoid OS specific proprietary dependencies. Security testing likewise confirmed that Ubuntu's multiuser authentication and POSIX permission model (`chmod 640`) provide straightforward, verifiable protection for sensitive user files, though administrators must remember that host level access to the `.vdi` file still bypasses guest permissions unless full disk encryption is enabled.

# 6. Technical Issues and Troubleshooting Methods

Three genuine technical issues arose during virtual machine setup and testing, each resolved through systematic diagnosis.

**VirtualBox NAT network interruption after host sleep.** During Ubuntu installation, the host laptop entered sleep mode, leaving the virtual network adapter (`enp0s8`) disconnected (`Network is unreachable`) and stalling the `subiquity` installer at `Mirror checking failed`. Opening a guest terminal revealed the missing IPv4 lease; toggling the VirtualBox virtual cable state (`setlinkstate1 off` then `on`) and refreshing NetworkManager restored the `10.0.2.15/24` NAT lease (`18.9 ms` ping to `1.1.1.1`), immediately unblocking the installation.

**ARM64 architecture and EFI boot configuration.** Standard x86_64 Ubuntu ISOs cannot boot natively on Apple Silicon hardware inside VirtualBox 7.2. Selecting the `Ubuntu_arm64` guest profile, enabling EFI firmware, attaching the official `ubuntu-24.04.5-desktop-arm64.iso` image, and routing both disk and optical media through the `VirtioSCSI` controller ensured native ARM64 virtualisation without slow binary translation.

**LibreOffice first launch dialogs and unattended testing.** On initial macOS launch, LibreOffice displayed a "Tip of the Day" modal and a Document Recovery prompt after forceful process termination. Disabling `ShowTipOfTheDay` in LibreOffice's user configuration, launching with `--norestore`, and terminating the application cleanly through the operating system quit event resolved both dialogs and produced clean test captures.

# 7. Conclusion

This practical assessment successfully deployed Ubuntu 24.04.5 LTS inside Oracle VirtualBox 7.2.22, verified core Linux command line administration, quantified live virtual machine resource behaviour, enforced discretionary file access controls with `chmod 640`, and benchmarked LibreOffice Writer across host and guest operating systems. Measured metrics (`93.9%` idle CPU, `2.8 GiB` available RAM, `0 B` swap, and `13 GiB` free disk space) demonstrated that 4 vCPUs, 4096 MB RAM, and 25 GB virtual storage provide reliable performance for desktop Linux evaluation. LibreOffice Writer delivered consistent authoring and PDF export functionality across both environments, confirming its suitability for multiplatform deployment once font consistency and virtualisation overhead are accounted for.

# References

Canonical Ltd. (2026). *Ubuntu Desktop Documentation: File permissions and command line tools*. https://ubuntu.com/tutorials/command-line-for-beginners

Oracle Corporation. (2026). *Oracle VirtualBox User Manual (Version 7.2)*. https://www.virtualbox.org/manual/

Silberschatz, A., Galvin, P. B., & Gagne, G. (2018). *Operating System Concepts* (10th ed.). John Wiley & Sons. ISBN 978-1119320913.

The Document Foundation. (2026). *LibreOffice Writer Guide*. https://documentation.libreoffice.org/en/english-documentation/
