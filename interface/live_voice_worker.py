from threading import Event
from queue import Queue
from PySide6.QtCore import QThread, Signal


class LiveVoiceWorker(QThread):
    state = Signal(str)
    heard = Signal(str)
    reply = Signal(str)
    error = Signal(str)
    idle = Signal()
    shutdown_requested = Signal()
    window_action = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.jobs = Queue()
        self.handsfree_stop = Event()
        self.exit_requested = Event()

    def submit(self, mode, text=''):
        if not self.exit_requested.is_set():
            self.jobs.put((mode, text))

    def stop_handsfree(self):
        self.handsfree_stop.set()

    def request_stop(self):
        if self.exit_requested.is_set():
            return
        self.exit_requested.set()
        self.handsfree_stop.set()
        self.jobs.put(('stop', ''))

    def window_command(self, command):
        actions = {
            'minimize bujji': 'mini', 'minimise bujji': 'mini',
            'mini mode': 'mini', 'restore bujji': 'restore',
            'restore the main window': 'restore', 'open bujji': 'restore',
            'maximize bujji': 'maximize', 'maximise bujji': 'maximize',
        }
        action = actions.get(command)
        if action:
            self.window_action.emit(action)
            return True
        return False

    def run(self):
        backend = None
        while True:
            mode, text = self.jobs.get()
            if mode == 'stop' or self.exit_requested.is_set():
                break
            try:
                self.state.emit('thinking')
                if backend is None:
                    from handsfree_app import HandsFreeBujji
                    backend = HandsFreeBujji()
                    original_voice = backend.emotion.voice.speak
                    original_listen = backend.listener.listen

                    def speak(*args, **kwargs):
                        if self.exit_requested.is_set():
                            return {'success': False, 'error': 'Stopping'}
                        message = args[0] if args else kwargs.get('text', '')
                        self.reply.emit(str(message))
                        self.state.emit('speaking')
                        try:
                            result = original_voice(*args, **kwargs)
                            if isinstance(result, dict) and not result.get('success'):
                                self.error.emit('Voice playback failed: ' + str(result.get('error')))
                            return result
                        finally:
                            self.state.emit('thinking')

                    def listen(*args, **kwargs):
                        if self.exit_requested.is_set():
                            return {'success': False, 'error': 'Stopping'}
                        self.state.emit('listening')
                        try:
                            kwargs.setdefault("cancel", lambda: self.exit_requested.is_set() or (mode == "handsfree" and self.handsfree_stop.is_set()))
                            result = original_listen(*args, **kwargs)
                            if result.get('success'):
                                self.heard.emit(str(result['text']))
                            return result
                        finally:
                            self.state.emit('thinking')

                    backend.emotion.voice.speak = speak
                    backend.listener.listen = listen
                if self.exit_requested.is_set():
                    continue
                backend.proactive.deliver()
                backend.reminders.deliver(backend.speak)
                backend.schedules.deliver(backend.speak)
                if mode == 'handsfree':
                    active = False
                    while not self.handsfree_stop.is_set():
                        if not active:
                            self.state.emit('standby')
                            detected = backend.wake.wait_for_wake_word(cancel=lambda: self.exit_requested.is_set() or self.handsfree_stop.is_set())
                            if self.handsfree_stop.is_set():
                                break
                            if not detected:
                                continue
                            active = True
                            backend.speak('Yes Ram! I am listening.', 'happy')
                        if self.handsfree_stop.is_set():
                            break
                        backend.proactive.deliver()
                        backend.reminders.deliver(backend.speak)
                        backend.schedules.deliver(backend.speak)
                        result = backend.listener.listen()
                        if self.handsfree_stop.is_set():
                            break
                        if not result.get('success'):
                            active = False
                            continue
                        command = backend.clean_command(result['text'])
                        normalized = command.casefold().rstrip('.!?')
                        if normalized in {'go to sleep', 'sleep', 'stop listening', 'standby', 'ok bye', 'okay bye', 'bye'}:
                            backend.speak('Okay Ram. I am on standby.', 'caring')
                            active = False
                        elif normalized in {'shutdown bujji', 'exit bujji', 'close bujji'}:
                            backend.speak('Goodbye Ram!', 'caring')
                            self.request_stop()
                            self.shutdown_requested.emit()
                            break
                        elif command:
                            if not self.window_command(normalized):
                                backend.execute(command)
                    continue
                if mode == 'voice':
                    result = backend.listener.listen()
                    if self.exit_requested.is_set():
                        continue
                    if not result.get('success'):
                        self.error.emit(str(result.get('error') or 'Speech not understood.'))
                        continue
                    text = result['text']
                else:
                    self.heard.emit(text)
                command = backend.clean_command(text)
                normalized = command.casefold().rstrip('.!?')
                if normalized in {'go to sleep', 'sleep', 'stop listening', 'standby', 'ok bye', 'okay bye', 'bye'}:
                    backend.speak('Okay Ram. I am on standby.', 'caring')
                elif normalized in {'shutdown bujji', 'exit bujji', 'close bujji'}:
                    backend.speak('Goodbye Ram!', 'caring')
                    self.request_stop()
                    self.shutdown_requested.emit()
                elif command and not self.exit_requested.is_set():
                    if not self.window_command(normalized):
                        backend.execute(command)
            except Exception as exc:
                self.error.emit(str(exc))
            finally:
                self.idle.emit()
        if backend is not None:
            # Existing background monitoring is process-local; GUI exits after thread ends.
            backend.running = False
            controller = getattr(backend, 'agent_controller', None)
            if controller is not None:
                controller.clear()
            try:
                backend.proactive.handle('disable notifications')
            except Exception as exc:
                print('[SHUTDOWN CLEANUP]', exc)
