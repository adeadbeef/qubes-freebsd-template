PORTNAME=	qubes-core-agent-passwordless-root
DISTVERSION=	4.2.8
CATEGORIES=	sysutils

USE_GITHUB=	yes
GH_ACCOUNT=	QubesOS
GH_PROJECT=	qubes-core-agent-linux
GH_TAGNAME=	v${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	Passwordless root access from normal user
WWW=		https://qubes-os.org
LICENSE=	BSD2CLAUSE

RUN_DEPENDS=	sudo:security/sudo

do-build:
do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/etc/sudoers.d/
	${INSTALL_DATA} ${FILESDIR}/qubes ${STAGEDIR}${PREFIX}/etc/sudoers.d/

.include <bsd.port.mk>
