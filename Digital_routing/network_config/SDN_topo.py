#!/usr/bin/env python3

from mininet.net import Mininet
from mininet.node import RemoteController, Node
from mininet.link import TCLink
from mininet.topo import Topo
from mininet.cli import CLI
from mininet.log import setLogLevel, info


class FullIPTopo(Topo):
    def build(self):
        num_hosts = 10
        num_routers = 30

        routers = []
        hosts = []

        # === STEP 1: Create routers as Linux hosts (to assign IPs) ===
        for i in range(1, num_routers + 1):
            router = self.addHost(f"r{i}")
            routers.append(router)

        # === STEP 2: Create hosts and connect to router pairs with IPs ===
        for i in range(0, num_hosts, 2):
            h1_idx = i + 1
            h2_idx = i + 2

            # Host IP and gateway subnet: 10.0.X.0/24
            h1_ip = f"10.0.{h1_idx}.10/24"
            h2_ip = f"10.0.{h2_idx}.10/24"
            r1_ip = f"10.0.{h1_idx}.1/24"
            r2_ip = f"10.0.{h2_idx}.1/24"

            h1 = self.addHost(f"h{h1_idx}")
            h2 = self.addHost(f"h{h2_idx}")
            hosts.extend([h1, h2])

            r_base = i * 2 + 1  # router base: 1, 5, 9...
            r1 = routers[r_base - 1]
            r2 = routers[r_base]

            # Host h1 ↔ r1 (with explicit IPs)
            self.addLink(h1, r1,
                         params1={'ip': h1_ip},
                         params2={'ip': r1_ip})

            # Host h2 ↔ r2
            self.addLink(h2, r2,
                         params1={'ip': h2_ip},
                         params2={'ip': r2_ip})

        # === STEP 3: Connect routers in overlapping triplets with /30 IPs ===
        rr_subnet_base = 1  # Track router-router subnet ID (192.168.X.0/30)
        for i in range(num_routers - 2):
            r1 = routers[i]
            r2 = routers[i + 1]
            r3 = routers[i + 2]

            # r1 <-> r2
            ip1 = f"192.168.{rr_subnet_base}.1/30"
            ip2 = f"192.168.{rr_subnet_base}.2/30"
            self.addLink(r1, r2,
                         params1={'ip': ip1},
                         params2={'ip': ip2})
            rr_subnet_base += 1

            # r2 <-> r3
            ip1 = f"192.168.{rr_subnet_base}.1/30"
            ip2 = f"192.168.{rr_subnet_base}.2/30"
            self.addLink(r2, r3,
                         params1={'ip': ip1},
                         params2={'ip': ip2})
            rr_subnet_base += 1

            # r1 <-> r3
            ip1 = f"192.168.{rr_subnet_base}.1/30"
            ip2 = f"192.168.{rr_subnet_base}.2/30"
            self.addLink(r1, r3,
                         params1={'ip': ip1},
                         params2={'ip': ip2})
            rr_subnet_base += 1


def run():
    topo = FullIPTopo()
    net = Mininet(
        topo=topo,
        controller=lambda name: RemoteController(
            name, ip="127.0.0.1", port=6653),
        link=TCLink,
        autoSetMacs=True,
        autoStaticArp=True,
        build=False
    )

    net.build()
    net.start()

    # === Configure default routes for hosts ===
    for i in range(1, 11):
        host = net.get(f"h{i}")
        gateway = f"10.0.{i}.1"
        host.cmd(f"ip route add default via {gateway}")

    # === Show interface and IP info ===
    info("\n=== Interface IP Assignments ===\n")
    for i in range(1, 11):
        h = net.get(f"h{i}")
        info(h.cmd("ip addr show"))

    for i in range(1, 31):
        r = net.get(f"r{i}")
        info(r.cmd("ip addr show"))

    CLI(net)
    net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    run()
