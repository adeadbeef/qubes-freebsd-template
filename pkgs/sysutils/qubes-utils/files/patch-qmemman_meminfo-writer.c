--- qmemman/meminfo-writer.c.orig	2026-10-20 16:51:46 UTC
+++ qmemman/meminfo-writer.c
@@ -11,11 +11,34 @@
 #include <string.h>
 #include <signal.h>
 
+#ifdef __FreeBSD__
+#include <kvm.h>
+#include <sys/vmmeter.h>
+#include <vm/vm_param.h>
+#include <sys/sysctl.h>
+#endif // __FreeBSD__
+
 long prev_used_mem;
 int used_mem_change_threshold;
 int delay;
 int usr1_received;
 
+#ifdef __FreeBSD__
+typedef struct {
+	uint64_t total;
+	uint32_t free;
+	uint32_t buffers;
+	uint32_t cached;
+	uint32_t swap_total;
+	uint32_t swap_free;
+} vmstats;
+
+uint64_t dom_current;
+vmstats vm_stats;
+int pg_size;
+kvm_t *kd;
+#endif
+
 const char *parse(const char *meminfo_buf, const char* dom_current_buf)
 {
 	const char *ptr = meminfo_buf;
@@ -29,6 +52,28 @@ const char *parse(const char *meminfo_buf, const char*
 	long long used_mem, used_mem_diff;
 	int nitems = 0;
 
+#ifdef __FreeBSD__
+	(void)meminfo_buf;
+	(void)dom_current_buf;
+	(void)val;
+	(void)len;
+	(void)ret;
+	(void)key;
+	(void)nitems;
+	(void)ptr;
+
+	if (dom_current) {
+		MemTotal = dom_current;
+	} else {
+		MemTotal = vm_stats.total;
+	}
+
+	MemFree = vm_stats.free;
+	Buffers = vm_stats.buffers;
+	Cached = vm_stats.cached;
+	SwapTotal = vm_stats.swap_total;
+	SwapFree = vm_stats.swap_free;
+#else
 	while (nitems != (1<<6)-1 || !*ptr) {
 		ret = sscanf(ptr, "%*s %lld kB\n%n", &val, &len);
 		if (ret < 1 || len < (int)sizeof (unsigned long long)) {
@@ -64,6 +109,7 @@ const char *parse(const char *meminfo_buf, const char*
 		if(DomTotal)
 			MemTotal = DomTotal;
 	}
+#endif // __FreeBSD__
 
 	used_mem =
 	    MemTotal - Buffers - Cached - MemFree + SwapTotal - SwapFree;
@@ -106,6 +152,7 @@ void usr1_handler(int sig __attribute__((__unused__)))
 	usr1_received = 1;
 }
 
+#ifndef __FreeBSD__
 static inline void pread0_string(int fd, char* buf, size_t buf_size)
 {
 	int n = pread(fd, buf, buf_size - 1, 0);
@@ -115,7 +162,66 @@ static inline void pread0_string(int fd, char* buf, si
 	}
 	buf[n] = 0;
 }
+#else
+static inline uint64_t vm_balloon_current() {
+	uint64_t current;
+	size_t size;
+	size = sizeof(current);
+	if (sysctlbyname("dev.xen.balloon.current", &current, &size, NULL, 0) < 0) {
+		perror("sysctlbyname");
+		exit(1);
+	}
 
+	return (uint64_t)current * (uint64_t)pg_size;
+}
+
+static void fetch_vmstats() {
+	struct kvm_swap swap;
+	int32_t pg_count, free_count, inactive_count, cache_count, laundry_count;
+	size_t size;
+
+	size = sizeof(pg_count);
+
+	if (kvm_getswapinfo(kd, &swap, 1, 0) < 0) {
+		kvm_close(kd);
+		perror("kvm_getswapinfo");
+		exit(1);
+	}
+
+	if (sysctlbyname("vm.stats.vm.v_page_count", &pg_count, &size, NULL, 0) < 0) {
+		perror("sysctlbyname");
+		exit(1);
+	}
+
+	if (sysctlbyname("vm.stats.vm.v_free_count", &free_count, &size, NULL, 0) < 0) {
+		perror("sysctlbyname");
+		exit(1);
+	}
+
+	if (sysctlbyname("vm.stats.vm.v_inactive_count", &inactive_count, &size, NULL, 0) < 0) {
+		perror("sysctlbyname");
+		exit(1);
+	}
+
+	if (sysctlbyname("vm.stats.vm.v_cache_count", &cache_count, &size, NULL, 0) < 0) {
+		perror("sysctlbyname");
+		exit(1);
+	}
+
+	if (sysctlbyname("vm.stats.vm.v_laundry_count", &laundry_count, &size, NULL, 0) < 0) {
+		perror("sysctlbyname");
+		exit(1);
+	}
+
+	vm_stats.total = (uint64_t)pg_count * (uint64_t)pg_size;
+	vm_stats.free = (uint64_t)free_count * (uint64_t)pg_size;
+	vm_stats.cached = (uint64_t)(inactive_count + cache_count) * (uint64_t)pg_size;
+	vm_stats.buffers = (uint64_t)laundry_count * (uint64_t)pg_size;
+	vm_stats.swap_free = (uint64_t)(swap.ksw_total - swap.ksw_used) * (uint64_t)pg_size;
+	vm_stats.swap_total = (uint64_t)swap.ksw_total * (uint64_t)pg_size;
+}
+#endif // !__FreeBSD__
+
 static void update(struct xs_handle *xs, int meminfo_fd, int dom_current_fd)
 {
 	char dom_current_buf[32];
@@ -123,6 +229,30 @@ static void update(struct xs_handle *xs, int meminfo_f
 	char meminfo_buf[4096];
 	const char *meminfo_data;
 
+#ifdef __FreeBSD__
+	(void)meminfo_fd;
+	(void)dom_current_fd;
+	(void)dom_current_buf;
+	(void)dom_current_buf2;
+	(void)meminfo_buf;
+
+	uint64_t dom_current2;
+	dom_current = vm_balloon_current();
+
+	for (;;) {
+		fetch_vmstats();
+		dom_current2 = vm_balloon_current();
+
+		if (dom_current2 == dom_current)
+			break;
+
+		fetch_vmstats();
+		dom_current = vm_balloon_current();
+
+		if (dom_current == dom_current2)
+			break;
+	}
+#else
 	pread0_string(dom_current_fd, dom_current_buf, sizeof(dom_current_buf));
 
 	/* check until the dom current reading is stable to avoid races */
@@ -139,6 +269,7 @@ static void update(struct xs_handle *xs, int meminfo_f
 		if(!strcmp(dom_current_buf, dom_current_buf2))
 			break;
 	}
+#endif // __FreeBSD__
 
 	meminfo_data = parse(meminfo_buf, dom_current_buf);
 	if (meminfo_data)
@@ -197,6 +328,16 @@ int main(int argc, char **argv)
 		}
 	}
 
+#ifdef __FreeBSD__
+	kd = kvm_open(NULL, "/dev/null", NULL, O_RDONLY, "kvm_open");
+	if (kd == NULL) {
+		perror("kvm_open");
+		return 1;
+	}
+
+	dom_current_fd = meminfo_fd = -1;
+	pg_size = getpagesize();
+#else
 	meminfo_fd = open("/proc/meminfo", O_RDONLY);
 	if (meminfo_fd < 0) {
 		perror("open /proc/meminfo");
@@ -207,6 +348,7 @@ int main(int argc, char **argv)
 		perror("open /sys/devices/system/xen_memory/xen_memory0/info/current_kb");
 		exit(1);
 	}
+#endif // __FreeBSD__
 	xs = xs_domain_open();
 	if (!xs) {
 		perror("xs_domain_open");
