from mininet.net import Mininet
from mininet.cli import CLI
from mininet.topo import Topo
from mininet.node import OVSSwitch
from mininet.node import Controller
from mininet.node import RemoteController
from mininet.node import Host
from mininet.node import OVSKernelSwitch
from mininet.link import TCLink
from mininet.node import OVSSwitch
from mininet.net import Containernet
from mininet.log import setLogLevel, info
import time
k = 4  # number of AS
Hosts = 4*k
Routers = 5*k+1
ASBR = 4
h = {}
r = {}


def run():
    net = Containernet(switch=OVSKernelSwitch, link=TCLink)
    # host
    for i in range(1, Hosts+1):
        h[f'{i}'] = net.addHost(
            f'h{i}', cls=Host)

    # Router
    for i in range(1, Routers+1):
        r[f'{i}'] = net.addDocker(
            f'r{i}',
            dimage="frrouting/frr:latest",
            ip=None,
            dcmd="bash -c /etc/frr/startup.sh",
            volumes=[
                "/home/tungdao/Mininet/Digital_routing/Router_config/configs/"f"r{i}/frr:/etc/frr"],
            cap_add=["NET_ADMIN", "SYS_ADMIN"]
        )
        r[f'{i}'].cmd('sysctl -w net.ipv4.ip_forward=1')
        time.sleep(1)
    # s1 = net.addSwitch('s1')
    # net.addLink(h['5'], s1, intfName1='h5-eth0', intfName2='s1-eth0')
    # net.addLink(s1, r['5'], intfName1='s1-eth1', intfName2='r5-eth0')
    # h['5'].cmd('ip addr add 2.5.0.20/24 brd + dev h5-eth0')
    # r['5'].cmd('ip addr add 2.5.0.1/24 brd + dev r5-eth0')
    # s1.cmd('ovs-vsctl set-fail-mode s1 standalone')
    h18 = net.addHost('h18', cls=Host)
    net.addLink(h['5'], h18, intfName1='h5-eth2', intfName2='h18-eth0')

    # h['5'].cmd(f'ip addr add 1.5.0.20/24 brd + dev h5-eth2')
    h18.cmd('ip addr add 1.5.0.21/24 brd + dev h18-eth0')
    # Add link between hosts and low-leveled routers
    for i in range(1, Hosts+1):
        net.addLink(h[f'{i}'], r[f'{i}'],
                    intfName1=f'h{i}-eth0', intfName2=f'r{i}-eth0', bw=50, delay='20ms', max_queue_size=300, loss=0.1, use_htb=True)

    # Add link between ASBR and low-leveled routers
    for i in range(1, Routers-4):
        k = i % 4
        if k == 0:
            k = 4

        if i < 5:
            net.addLink(r[f'{i}'], r['17'],
                        intfName1=f'r{i}-eth1', intfName2=f'r17-eth{k}', bw=50, delay='20ms', max_queue_size=300, loss=0.1, use_htb=True)
        elif i < 9:
            net.addLink(r[f'{i}'], r['18'],
                        intfName1=f'r{i}-eth1', intfName2=f'r18-eth{k}', bw=50, delay='20ms', max_queue_size=300, loss=0.1, use_htb=True)
        elif i < 13:
            net.addLink(r[f'{i}'], r['19'],
                        intfName1=f'r{i}-eth1', intfName2=f'r19-eth{k}', bw=50, delay='20ms', max_queue_size=300, loss=0.1, use_htb=True)
        else:
            net.addLink(r[f'{i}'], r['20'],
                        intfName1=f'r{i}-eth1', intfName2=f'r20-eth{k}', bw=50, delay='20ms', max_queue_size=300, loss=0.1, use_htb=True)
    # Add link between ASBR and central router
    for i in range(17, 17+ASBR):
        k = i % 4
        if k == 0:
            k = 4
        net.addLink(r[f'{i}'], r['21'],
                    intfName1=f'r{i}-eth5', intfName2=f'r21-eth{k}', bw=50, delay='20ms', max_queue_size=300, loss=0.1, use_htb=True)
    # Add link between ASBRs
    # for i in range(17, ASBR+17):
        # if i < 20:
        # net.addLink(r[f'{i}'], r[f'{i+1}'],
        #            intfName1=f'r{i}-eth6', intfName2=f'r{i+1}-eth7', bw=50, delay='20ms', max_queue_size=300, loss=0.1, use_htb=True)
        # else:
        # net.addLink(r['20'], r['17'], intfName1='r20-eth6',
        #    intfName2='r17-eth7', bw=50, delay='20ms', max_queue_size=300, loss=0.1, use_htb=True)
    # Add ip address to host
    for i in range(1, Hosts+1):
        h[f'{i}'].cmd(f'ip addr add 192.{i}.0.20/24 brd + dev h{i}-eth0')
        h[f'{i}'].cmd(f'ip route add default via 192.{i}.0.1 dev h{i}-eth0')
    # Add ip address to low-leveled router interface
    for i in range(1, Hosts+1):
        r[f'{i}'].cmd(f"ip addr add 192.{i}.0.1/24 brd + dev r{i}-eth0")
        r[f'{i}'].cmd(f"ip addr add 10.{i}.0.2/24 brd + dev r{i}-eth1")
    # Add ip address to ABR interface with the low-leveled routers and ASBR
    for i in range(1, 5):
        r['17'].cmd(f"ip addr add 10.{i}.0.1/24 brd + dev r17-eth{i}")  # good
    for i in range(5, 9):
        k = i % 4
        if k == 0:
            k = 4
        r['18'].cmd(f"ip addr add 10.{i}.0.1/24 brd + dev r18-eth{k}")
    for i in range(9, 13):
        k = i % 4
        if k == 0:
            k = 4
        r['19'].cmd(f"ip addr add 10.{i}.0.1/24 brd + dev r19-eth{k}")
    for i in range(13, 17):
        k = i % 4
        if k == 0:
            k = 4
        r['20'].cmd(f"ip addr add 10.{i}.0.1/24 brd + dev r20-eth{k}")
    # Add ip address to ABRs
    for i in range(17, 17+ASBR):
        r[f'{i}'].cmd(f"ip addr add 10.{i}.0.2/24 brd + dev r{i}-eth5")
       # r[f'{i}'].cmd(f"ip addr add 11.{i}.0.1/24 brd + dev r{i}-eth6")
        # if i < 20:
        #  r[f'{i+1}'].cmd(f"ip addr add 11.{i}.0.2/24 brd + dev r{i+1}-eth7")
       # else:
        #   r['17'].cmd('ip addr add 11.20.0.2/24 brd + dev r17-eth7')
    # Add ip address to ASBR
    for i in range(17, 17+ASBR):
        k = i % 4
        if k == 0:
            k = 4
        r['21'].cmd(f"ip addr add 10.{i}.0.1/24 brd + dev r21-eth{k}")

    CLI(net)
    net.stop()


if __name__ == "__main__":
    setLogLevel('info')
    run()
