import ctypes
from ctypes import wintypes, HRESULT, POINTER, c_float, c_int, c_void_p, byref

try:
    import comtypes
    from comtypes import GUID, IUnknown, COMMETHOD
except ImportError:
    comtypes = None

IID_ISimpleAudioVolume = GUID("{87CE5498-68D6-44E5-9215-6DA47EF883D8}") if comtypes else None
IID_IAudioSessionControl = GUID("{F4B1A599-7266-4319-A8CA-E70ACB11E8CD}") if comtypes else None
IID_IAudioSessionManager2 = GUID("{77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F}") if comtypes else None
IID_IMMDeviceEnumerator = GUID("{A95664D2-9614-4F35-A746-DE8DB63617E6}") if comtypes else None
CLSID_MMDeviceEnumerator = GUID("{BCDE0395-E52F-467C-8E3D-C4579291692E}") if comtypes else None
IID_IMMDeviceCollection = GUID("{0BD7A1BE-7A1A-44DB-8397-CC5392387B4E}") if comtypes else None

if comtypes:
    class ISimpleAudioVolume(IUnknown):
        _iid_ = IID_ISimpleAudioVolume
        _methods_ = [
            COMMETHOD([], HRESULT, 'SetMasterVolume',
                      (['in'], c_float, 'fLevel'),
                      (['in'], POINTER(GUID), 'EventContext')),
            COMMETHOD([], HRESULT, 'GetMasterVolume',
                      (['out'], POINTER(c_float), 'pfLevel')),
            COMMETHOD([], HRESULT, 'SetMute',
                      (['in'], wintypes.BOOL, 'bMute'),
                      (['in'], POINTER(GUID), 'EventContext')),
            COMMETHOD([], HRESULT, 'GetMute',
                      (['out'], POINTER(wintypes.BOOL), 'pbMute')),
        ]

    class IAudioSessionControl(IUnknown):
        _iid_ = IID_IAudioSessionControl
        _methods_ = [
            COMMETHOD([], HRESULT, 'GetState', (['out'], POINTER(c_int), 'pRetVal')),
            COMMETHOD([], HRESULT, 'GetDisplayName', (['out'], POINTER(wintypes.LPWSTR), 'pRetVal')),
            COMMETHOD([], HRESULT, 'SetDisplayName', (['in'], wintypes.LPCWSTR, 'Value'), (['in'], POINTER(GUID), 'EventContext')),
            COMMETHOD([], HRESULT, 'GetIconPath', (['out'], POINTER(wintypes.LPWSTR), 'pRetVal')),
            COMMETHOD([], HRESULT, 'SetIconPath', (['in'], wintypes.LPCWSTR, 'Value'), (['in'], POINTER(GUID), 'EventContext')),
            COMMETHOD([], HRESULT, 'GetGroupingParam', (['out'], POINTER(GUID), 'pRetVal')),
            COMMETHOD([], HRESULT, 'SetGroupingParam', (['in'], POINTER(GUID), 'Override'), (['in'], POINTER(GUID), 'EventContext')),
            COMMETHOD([], HRESULT, 'RegisterAudioSessionNotification', (['in'], c_void_p, 'NewNotifications')),
            COMMETHOD([], HRESULT, 'UnregisterAudioSessionNotification', (['in'], c_void_p, 'NewNotifications'))
        ]

    class IAudioSessionEnumerator(IUnknown):
        _iid_ = GUID('{E2F5E06D-60B0-452E-A814-3FF87FF0E424}')
        _methods_ = [
            COMMETHOD([], HRESULT, 'GetCount', (['out'], POINTER(c_int), 'SessionCount')),
            COMMETHOD([], HRESULT, 'GetSession', (['in'], c_int, 'SessionIndex'), (['out'], POINTER(POINTER(IAudioSessionControl)), 'Session'))
        ]

    class IAudioSessionManager2(IUnknown):
        _iid_ = IID_IAudioSessionManager2
        _methods_ = [
            COMMETHOD([], HRESULT, 'GetAudioSessionControl', (['in'], POINTER(GUID), 'AudioSessionGuid'), (['in'], wintypes.DWORD, 'StreamFlags'), (['out'], POINTER(POINTER(IAudioSessionControl)), 'SessionControl')),
            COMMETHOD([], HRESULT, 'GetSimpleAudioVolume', (['in'], POINTER(GUID), 'AudioSessionGuid'), (['in'], wintypes.DWORD, 'StreamFlags'), (['out'], POINTER(POINTER(ISimpleAudioVolume)), 'AudioVolume')),
            COMMETHOD([], HRESULT, 'GetSessionEnumerator', (['out'], POINTER(POINTER(IAudioSessionEnumerator)), 'SessionEnum')),
            COMMETHOD([], HRESULT, 'RegisterSessionNotification', (['in'], c_void_p, 'NewNotifications')),
            COMMETHOD([], HRESULT, 'UnregisterSessionNotification', (['in'], c_void_p, 'NewNotifications')),
            COMMETHOD([], HRESULT, 'RegisterDuckNotification', (['in'], wintypes.LPCWSTR, 'sessionID'), (['in'], c_void_p, 'duckNotification')),
            COMMETHOD([], HRESULT, 'UnregisterDuckNotification', (['in'], c_void_p, 'duckNotification'))
        ]

    class IMMDevice(IUnknown):
        _iid_ = GUID('{D666063F-1587-4E43-81F1-B948E807363F}')
        _methods_ = [
            COMMETHOD([], HRESULT, 'Activate', (['in'], POINTER(GUID), 'iid'), (['in'], wintypes.DWORD, 'dwClsCtx'), (['in'], c_void_p, 'pActivationParams'), (['out'], POINTER(POINTER(IUnknown)), 'ppInterface')),
            COMMETHOD([], HRESULT, 'OpenPropertyStore', (['in'], wintypes.DWORD, 'stgmAccess'), (['out'], POINTER(c_void_p), 'ppProperties')),
            COMMETHOD([], HRESULT, 'GetId', (['out'], POINTER(wintypes.LPWSTR), 'ppstrId')),
            COMMETHOD([], HRESULT, 'GetState', (['out'], POINTER(wintypes.DWORD), 'pdwState'))
        ]

    class IMMDeviceCollection(IUnknown):
        _iid_ = IID_IMMDeviceCollection
        _methods_ = [
            COMMETHOD([], HRESULT, 'GetCount', (['out'], POINTER(wintypes.UINT), 'pcDevices')),
            COMMETHOD([], HRESULT, 'GetDevice', (['in'], wintypes.UINT, 'nDevice'), (['out'], POINTER(POINTER(IMMDevice)), 'ppDevice'))
        ]

    class IMMDeviceEnumerator(IUnknown):
        _iid_ = IID_IMMDeviceEnumerator
        _methods_ = [
            COMMETHOD([], HRESULT, 'EnumAudioEndpoints', (['in'], c_int, 'dataFlow'), (['in'], wintypes.DWORD, 'dwStateMask'), (['out'], POINTER(POINTER(IMMDeviceCollection)), 'ppDevices')),
            COMMETHOD([], HRESULT, 'GetDefaultAudioEndpoint', (['in'], c_int, 'dataFlow'), (['in'], c_int, 'role'), (['out'], POINTER(POINTER(IMMDevice)), 'ppEndpoint')),
            COMMETHOD([], HRESULT, 'GetDevice', (['in'], wintypes.LPCWSTR, 'pwstrId'), (['out'], POINTER(POINTER(IMMDevice)), 'ppDevice')),
            COMMETHOD([], HRESULT, 'RegisterEndpointNotificationCallback', (['in'], c_void_p, 'pClient')),
            COMMETHOD([], HRESULT, 'UnregisterEndpointNotificationCallback', (['in'], c_void_p, 'pClient'))
        ]

class AudioMuter:
    def __init__(self):
        self._muted_volumes = []
        self._is_active = False

    def mute_other_apps(self):
        if not comtypes or self._is_active:
            return
        
        try:
            self._muted_volumes = []
            enumerator = comtypes.CoCreateInstance(
                CLSID_MMDeviceEnumerator,
                IMMDeviceEnumerator,
                comtypes.CLSCTX_INPROC_SERVER
            )
            
            endpoints = enumerator.EnumAudioEndpoints(1, 1)
            num_endpoints = endpoints.GetCount()
            
            for ep_idx in range(num_endpoints):
                try:
                    device = endpoints.GetDevice(ep_idx)
                    mgr_unknown = device.Activate(byref(IID_IAudioSessionManager2), comtypes.CLSCTX_ALL, None)
                    mgr = mgr_unknown.QueryInterface(IAudioSessionManager2)
                    session_enum = mgr.GetSessionEnumerator()
                    count = session_enum.GetCount()
                    
                    for s_idx in range(count):
                        try:
                            session = session_enum.GetSession(s_idx)
                            disp_name = session.GetDisplayName() or ""
                            icon_path = session.GetIconPath() or ""
                            
                            if "audiosrv" in disp_name.lower() or "audiosrv" in icon_path.lower():
                                continue
                                
                            vol = session.QueryInterface(ISimpleAudioVolume)
                            if not vol.GetMute():
                                vol.SetMute(True, None)
                                self._muted_volumes.append(vol)
                        except Exception:
                            continue
                except Exception:
                    continue
                    
            self._is_active = True
        except Exception:
            self._muted_volumes = []
            self._is_active = False

    def unmute_other_apps(self):
        if not self._is_active and not self._muted_volumes:
            return
            
        for vol in self._muted_volumes:
            try:
                vol.SetMute(False, None)
            except Exception:
                pass
                
        self._muted_volumes = []
        self._is_active = False
