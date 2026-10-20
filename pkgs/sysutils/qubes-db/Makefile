PORTNAME=	qubes-db
DISTVERSION=	4.2.8
CATEGORIES=	sysutils

USE_GITHUB=	yes
GH_ACCOUNT=	QubesOS
GH_PROJECT=	qubes-core-qubesdb
GH_TAGNAME=	v${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	QubesDB tools
WWW=		https://qubes-os.org
LICENSE=	BSD2CLAUSE

USE_RC_SUBR=	qubesdb

LIB_DEPENDS=	libvchan-xen.so:sysutils/qubes-libvchan-xen \
		libqubesdb.so:sysutils/qubes-db-libs

BUILD_DEPENDS=	qubes-libvchan-xen>0:sysutils/qubes-libvchan-xen \
		qubes-db-libs>0:sysutils/qubes-db-libs

USES=		gmake localbase:ldflags pkgconfig

CFLAGS+=	-Wno-unused-command-line-argument -include string.h
MAKE_ARGS=	SYSTEMD=0
MAKE_ENV=	CFLAGS='${CFLAGS}'

do-build:
	${MAKE_ENV} ${MAKE_CMD} -C ${WRKSRC}/daemon ${MAKE_ARGS}
	${MAKE_ENV} ${MAKE_CMD} -C ${WRKSRC}/client qubesdb-cmd ${MAKE_ARGS}

do-install:
	${MAKE_CMD} -C ${WRKSRC}/daemon install SBINDIR=${STAGEDIR}${PREFIX}/bin
	${MAKE_CMD} -C ${WRKSRC}/client install BINDIR=${STAGEDIR}${PREFIX}/bin LIBDIR=${STAGEDIR}${PREFIX}/lib
	rm -f ${STAGEDIR}${PREFIX}/lib/libqubesdb.so*

.include <bsd.port.mk>
