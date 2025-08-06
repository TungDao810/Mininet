from mininet.topo import Topo
from mininet.net import Mininet
from mininet.node import Node, OVSKernelSwitch
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel


class LinuxRouter(Node):
    def config(self, **params):
        super().config(**params)
        self.cmd('sysctl -w net.ipv4.ip_forward=1')

    def terminate(self):
        self.cmd('sysctl -w net.ipv4.ip_forward=0')
        super().terminate()


class PingTopo(Topo):
    def build(self):
        h1 = self.addHost('h1')  # Don't set IP here
        r1 = self.addNode('r1', cls=LinuxRouter)
        s1 = self.addSwitch('s1', cls=OVSKernelSwitch)

        self.addLink(h1, s1)
        self.addLink(r1, s1)


def run():
    net = Mininet(topo=PingTopo(), link=TCLink, controller=None)
    net.start()

    # MANUAL IP setup
    net['h1'].cmd('ifconfig h1-eth0 192.1.1.20/24 up')
    net['h1'].cmd('ip route add default via 192.1.1.1')

    net['r1'].cmd('ifconfig r1-eth0 192.1.1.1/24 up')

    # Test and show interfaces
    print(net['h1'].cmd('ping -c 3 192.1.1.1'))
    print(net['h1'].cmd('ifconfig'))
    print(net['r1'].cmd('ifconfig'))

    CLI(net)
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    run()
