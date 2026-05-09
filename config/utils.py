import time


def set_param_safe(device, param, value, description=""):
    try:
        device.set_parameter(param, value)
        desc = f" {description}" if description else ""
        print(f"[OK] {param} configurado{desc}")
        return True
    except Exception as e:
        desc = f" {description}" if description else ""
        print(f"[AVISO] {param}{desc} nao disponivel: {e}")
        return False


def get_param_safe(device, param):
    try:
        return device.get_parameter(param)
    except Exception:
        return None


def print_param_safe(device, param):
    value = get_param_safe(device, param)
    if value is not None:
        print(f"  {param} = {value.hex().upper()}")
    else:
        print(f"  {param} = nao disponivel")


def discover_remote(local_device, target_addr=None, target_ni=None, timeout_s=15):
    network = local_device.get_network()

    try:
        network.set_discovery_timeout(timeout_s)
    except Exception:
        pass

    print("Iniciando descoberta de nos...")
    network.start_discovery_process()

    while network.is_discovery_running():
        time.sleep(0.5)

    devices = network.get_devices()

    if not devices:
        print("[ERRO] Nenhum no encontrado na rede.")
        return None

    for remote in devices:
        addr64 = str(remote.get_64bit_addr())
        ni = remote.get_node_id() or ""
        print(f"  No encontrado: {addr64} | NI={ni}")

        if target_addr and addr64.upper() == target_addr.upper():
            return remote
        if target_ni and ni.upper() == target_ni.upper():
            return remote

    print(f"[ERRO] No alvo nao encontrado (addr={target_addr}, NI={target_ni}).")
    return None
