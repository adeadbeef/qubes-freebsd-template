--- gui-agent/qubes-gui-runuser.c.orig	2026-10-27 03:00:54 UTC
+++ gui-agent/qubes-gui-runuser.c
@@ -19,13 +19,17 @@
  *
  */
 
+#ifndef __FreeBSD__
 #define HAVE_PAM
+#endif // __FreeBSD__
 
 #include <stdio.h>
 #include <stdlib.h>
 #include <unistd.h>
 #include <string.h>
+#ifdef HAVE_VT
 #include <linux/vt.h>
+#endif
 #include <sys/ioctl.h>
 #include <sys/types.h>
 #include <sys/wait.h>
@@ -35,14 +39,23 @@
 #include <err.h>
 #include <stdbool.h>
 #include <qubesdb-client.h>
+#ifdef HAVE_PAM
 #include <dbus/dbus.h>
+#endif // HAVE_PAM
 
+#ifdef __FreeBSD__
+#include <signal.h>
+
+extern char **environ;
+#endif // __FreeBSD__
+
 #ifdef HAVE_PAM
 #include <security/pam_appl.h>
 #endif
 
 pid_t fork_pid = 0;
 
+#ifdef HAVE_PAM
 /* Note: augment_pam_env_with_systemd_env expects out_env_ref to be pointer to
  * a NULL-terminated array of strings consisting of equals-sign-separated
  * key-value pairs. All items in out_env_ref MUST be heap-allocated, as this
@@ -285,7 +298,6 @@ dbus_cleanup:
     *out_env_ref = out_env_arr;
 }
 
-#ifdef HAVE_PAM
 static int pam_conv_callback(int num_msg, const struct pam_message **msg,
         struct pam_response **resp, void *appdata_ptr __attribute__((__unused__)))
 {
@@ -435,6 +447,7 @@ static pid_t do_execute(char *user, char *path, char *
         if (retval != PAM_SUCCESS)
             goto error;
     }
+#ifdef HAVE_VT
     if (isatty(0) && (tty=ttyname(0))) {
         retval = pam_set_item(pamh, PAM_TTY, tty);
         if (retval != PAM_SUCCESS)
@@ -451,6 +464,7 @@ static pid_t do_execute(char *user, char *path, char *
                 perror("ioctl(VT_ACTIVATE)");
         }
     }
+#endif // HAVE_VT
 
     /* authenticate */
     retval = pam_authenticate(pamh, 0);
@@ -553,7 +567,6 @@ static pid_t do_execute(char *user, char *path, char *
  */
 static pid_t do_execute(char *user, char *path, char **argv)
 {
-    pid_t pid;
     int retval;
     struct passwd *pw;
 
@@ -590,8 +603,9 @@ static pid_t do_execute(char *user, char *path, char *
     if (retval == -1)
         warn("chdir(%s)", pw->pw_dir);
 
-    execve(path, argv, env);
+    execve(path, argv, environ);
     perror("execve cmd");
+error:
     return -1;
 }
 #endif
