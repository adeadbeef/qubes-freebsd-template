--- qubes-rpc/qfile-unpacker.c.orig	2026-10-20 18:05:50 UTC
+++ qubes-rpc/qfile-unpacker.c
@@ -10,7 +10,11 @@
 #include <fcntl.h>
 #include <string.h>
 #include <unistd.h>
+#ifdef __FreeBSD__
+#include <mntopts.h>
+#else
 #include <sys/fsuid.h>
+#endif // __FreeBSD__
 #include <gui-fatal.h>
 #include <errno.h>
 #include <libqubes-rpc-filecopy.h>
@@ -31,8 +35,10 @@ char *prepare_creds_return_dir(int uid)
         gui_fatal("Error setting group permissions");
     if (initgroups(pwd->pw_name, pwd->pw_gid) < 0)
         gui_fatal("Error initializing groups");
+#ifndef __FreeBSD__
     if (setfsuid(pwd->pw_uid) < 0)
         gui_fatal("Error setting filesystem level permissions");
+#endif // __FreeBSD__
     return pwd->pw_dir;
 }
 
@@ -70,6 +76,22 @@ int main(int argc, char ** argv)
         if (asprintf(&incoming_dir, "%s/%s", incoming_dir_root, remote_domain) < 0)
             gui_fatal("Error allocating memory");
         mkdir(incoming_dir, 0700);
+
+#ifdef __FreeBSD__
+        /* FreeBSD does not have a fs uid, so manully change owner */
+        struct passwd *pwd;
+        pwd = getpwuid(uid);
+        if (!pwd) {
+            gui_fatal("Error getting user info %d", uid);
+        }
+
+        if (chown(incoming_dir_root, uid, pwd->pw_gid) < 0) {
+            gui_fatal("Error changing owner %s", incoming_dir_root);
+        }
+        if (chown(incoming_dir, uid, pwd->pw_gid) < 0) {
+            gui_fatal("Error changing owner %s", incoming_dir);
+        }
+#endif
     }
 
     for (i = 3; i < argc; i++) {
@@ -88,8 +110,22 @@ int main(int argc, char ** argv)
     if (chdir(incoming_dir))
         gui_fatal("Error chdir to %s", incoming_dir);
 
+#ifdef __FreeBSD__
+    struct iovec *iov = NULL;
+    int iovlen = 0;
+
+    build_iovec(&iov, &iovlen, "fstype", "nullfs", (size_t)-1);
+    build_iovec(&iov, &iovlen, "fspath", ".", (size_t)-1);
+    build_iovec(&iov, &iovlen, "target", incoming_dir, (size_t)-1);
+
+    ret = nmount(iov, iovlen, MNT_NOSUID|MNT_NOEXEC);
+    free_iovec(&iov, &iovlen);
+    if (ret < 0)
+        gui_fatal("Failed to mount a directory %s", incoming_dir);
+#else
     if (mount(".", ".", NULL, MS_BIND | MS_NODEV | MS_NOEXEC | MS_NOSUID, NULL) < 0)
         gui_fatal("Failed to mount a directory %s", incoming_dir);
+#endif // __FreeBSD__
 
     /* parse the input in unprivileged child process, parent will hold root
      * access to unmount incoming dir */
@@ -97,6 +133,8 @@ int main(int argc, char ** argv)
         case -1:
             gui_fatal("Failed to create new process");
         case 0:
+#ifndef __FreeBSD__
+            /* can not do the O_TMPFILE trick on FreeBSD */
             if (asprintf(&procdir_path, "/proc/%d/fd", getpid()) < 0) {
                 gui_fatal("Error allocating memory");
             }
@@ -106,6 +144,10 @@ int main(int argc, char ** argv)
             else
                 set_procfs_fd(procfs_fd);
             free(procdir_path);
+#else
+            (void)procfs_fd;
+            (void)procdir_path;
+#endif // !__FreeBSD__
 
             if (chroot("."))
                 gui_fatal("Error chroot to %s", incoming_dir);
@@ -119,7 +161,13 @@ int main(int argc, char ** argv)
     if (waitpid(pid, &ret, 0) < 0) {
         gui_fatal("Failed to wait for child process");
     }
+
+#ifdef __FreeBSD__
+    chdir("/");
+    if (unmount(incoming_dir, 0) < 0)
+#else
     if (umount2(".", MNT_DETACH) < 0)
+#endif // __FreeBSD__
         gui_fatal("Cannot umount incoming directory");
     if (!WIFEXITED(ret)) {
         gui_fatal("Child process exited abnormally");
