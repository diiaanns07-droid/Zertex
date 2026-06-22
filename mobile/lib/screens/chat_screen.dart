import 'package:flutter/material.dart';
import 'package:flutter_markdown/flutter_markdown.dart';
import 'package:provider/provider.dart';
import '../models/equipment.dart';
import '../services/api_service.dart';
import '../theme/app_theme.dart';

class ChatScreen extends StatefulWidget {
  final String? equipmentId;
  final String? equipmentName;
  final bool showBack;

  const ChatScreen({
    super.key,
    this.equipmentId,
    this.equipmentName,
    this.showBack = true,
  });

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final List<ChatMessage> _messages = [];
  final _ctrl   = TextEditingController();
  final _scroll = ScrollController();
  bool _sending = false;
  bool _hasText = false;

  static const _suggestions = [
    'Как запустить?',
    'Коды ошибок',
    'График ТО',
    'Замена расходников',
  ];

  @override
  void initState() {
    super.initState();
    _ctrl.addListener(() {
      final v = _ctrl.text.trim().isNotEmpty;
      if (v != _hasText) setState(() => _hasText = v);
    });
    _addWelcome();
  }

  @override
  void dispose() {
    _ctrl.dispose();
    _scroll.dispose();
    super.dispose();
  }

  void _addWelcome() {
    final name = widget.equipmentName ?? 'завода';
    _messages.add(ChatMessage(
      text: widget.equipmentId != null
          ? 'Привет! Я готов помочь с **$name**.\n\nОпишите проблему — например: *"не подаётся герметик"* или *"машина не запускается"*.'
          : 'Привет! Я ИИ-помощник **EuroGlass**.\n\nВыберите оборудование или опишите проблему.',
      isUser: false,
      time: DateTime.now(),
    ));
  }

  Future<void> _send([String? preset]) async {
    final text = (preset ?? _ctrl.text).trim();
    if (text.isEmpty || _sending) return;
    _ctrl.clear();
    setState(() {
      _messages.add(ChatMessage(text: text, isUser: true, time: DateTime.now()));
      _sending = true;
    });
    _scrollToBottom();

    try {
      final api = context.read<ApiService>();
      final answer = await api.sendChatMessage(
          message: text, equipmentId: widget.equipmentId);
      setState(() {
        _messages.add(ChatMessage(text: answer, isUser: false, time: DateTime.now()));
        _sending = false;
      });
    } catch (_) {
      setState(() {
        _messages.add(ChatMessage(
          text: 'Ошибка соединения с сервером.',
          isUser: false,
          time: DateTime.now(),
        ));
        _sending = false;
      });
    }
    _scrollToBottom();
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scroll.hasClients) {
        _scroll.animateTo(_scroll.position.maxScrollExtent,
            duration: const Duration(milliseconds: 300), curve: Curves.easeOut);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return Scaffold(
      backgroundColor: c.bg,
      appBar: _buildAppBar(),
      body: Column(
        children: [
          Expanded(
            child: ListView.builder(
              controller: _scroll,
              padding: const EdgeInsets.only(top: 16, left: 16, right: 16, bottom: 16),
              itemCount: _messages.length + (_sending ? 1 : 0),
              itemBuilder: (ctx, i) {
                if (_sending && i == _messages.length) return _buildTyping();
                final msg = _messages[i];
                return Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    if (i == 0 && widget.equipmentId == null) _buildSuggestions(),
                    _buildBubble(msg),
                  ],
                );
              },
            ),
          ),
          _buildInput(),
        ],
      ),
    );
  }

  // ── AppBar ───────────────────────────────────────────────────────────────────
  PreferredSizeWidget _buildAppBar() {
    final c = context.colors;
    return PreferredSize(
      preferredSize: const Size.fromHeight(64),
      child: Container(
        decoration: BoxDecoration(
          color: c.surface,
          border: Border(bottom: BorderSide(color: c.border)),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withValues(alpha: 0.04),
              blurRadius: 8,
              offset: const Offset(0, 2),
            ),
          ],
        ),
        child: SafeArea(
          bottom: false,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 10),
            child: Row(
              children: [
                if (widget.showBack)
                  IconButton(
                    icon: Icon(Icons.arrow_back, color: c.t2),
                    onPressed: () => Navigator.pop(context),
                  )
                else
                  const SizedBox(width: 16),
                Container(
                  width: 36, height: 36,
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      colors: [c.primary, c.primaryDk],
                    ),
                    borderRadius: BorderRadius.circular(10),
                  ),
                  child: const Icon(Icons.smart_toy_outlined,
                      color: Colors.white, size: 18),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Text(
                        'ИИ Помощник',
                        style: TextStyle(
                          color: c.t1, fontSize: 15, fontWeight: FontWeight.w600,
                          letterSpacing: -0.2,
                        ),
                      ),
                      Text(
                        widget.equipmentName ?? 'Онлайн',
                        style: TextStyle(
                          color: widget.equipmentName != null ? c.t3 : c.green,
                          fontSize: 11,
                        ),
                      ),
                    ],
                  ),
                ),
                IconButton(
                  icon: Icon(Icons.refresh_rounded, color: c.t3),
                  onPressed: () => setState(() {
                    _messages.clear();
                    _addWelcome();
                  }),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  // ── Suggestions ──────────────────────────────────────────────────────────────
  Widget _buildSuggestions() {
    final c = context.colors;
    return Padding(
      padding: const EdgeInsets.only(bottom: 20),
      child: Wrap(
        spacing: 8,
        runSpacing: 8,
        children: _suggestions.map((s) {
          return GestureDetector(
            onTap: () => _send(s),
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
              decoration: BoxDecoration(
                color: c.surface,
                borderRadius: BorderRadius.circular(20),
                border: Border.all(color: c.borderMd),
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withValues(alpha: 0.04),
                    blurRadius: 4,
                    offset: const Offset(0, 1),
                  ),
                ],
              ),
              child: Text(s,
                  style: TextStyle(
                      color: c.t2, fontSize: 12, fontWeight: FontWeight.w500)),
            ),
          );
        }).toList(),
      ),
    );
  }

  // ── Message bubble ───────────────────────────────────────────────────────────
  Widget _buildBubble(ChatMessage msg) {
    final c = context.colors;
    if (msg.isUser) {
      return Align(
        alignment: Alignment.centerRight,
        child: Container(
          margin: const EdgeInsets.only(bottom: 12, left: 60),
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          decoration: BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: [c.primary, c.primaryDk],
            ),
            borderRadius: const BorderRadius.only(
              topLeft: Radius.circular(18),
              topRight: Radius.circular(18),
              bottomLeft: Radius.circular(18),
              bottomRight: Radius.circular(4),
            ),
          ),
          child: Text(msg.text,
              style: const TextStyle(
                  color: Colors.white, fontSize: 14, height: 1.45)),
        ),
      );
    }

    return Align(
      alignment: Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.only(bottom: 12, right: 60),
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
        decoration: BoxDecoration(
          color: c.surface,
          borderRadius: const BorderRadius.only(
            topLeft: Radius.circular(4),
            topRight: Radius.circular(18),
            bottomLeft: Radius.circular(18),
            bottomRight: Radius.circular(18),
          ),
          border: Border.all(color: c.border),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withValues(alpha: 0.04),
              blurRadius: 6,
              offset: const Offset(0, 2),
            ),
          ],
        ),
        child: MarkdownBody(
          data: msg.text,
          styleSheet: MarkdownStyleSheet(
            p: TextStyle(fontSize: 14, height: 1.55, color: c.t1),
            strong: TextStyle(fontWeight: FontWeight.w600, color: c.t1),
            h3: TextStyle(fontSize: 15, fontWeight: FontWeight.w700, color: c.t1),
            code: TextStyle(
                fontSize: 13,
                backgroundColor: c.surface2,
                color: c.primary),
            blockquotePadding:
                const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
            blockquoteDecoration: BoxDecoration(
              color: c.primary.withValues(alpha: 0.06),
              borderRadius: BorderRadius.circular(6),
              border: Border(left: BorderSide(color: c.primary, width: 3)),
            ),
          ),
        ),
      ),
    );
  }

  // ── Typing indicator ─────────────────────────────────────────────────────────
  Widget _buildTyping() {
    final c = context.colors;
    return Align(
      alignment: Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.only(bottom: 12),
        padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 16),
        decoration: BoxDecoration(
          color: c.surface,
          borderRadius: const BorderRadius.only(
            topLeft: Radius.circular(4),
            topRight: Radius.circular(18),
            bottomLeft: Radius.circular(18),
            bottomRight: Radius.circular(18),
          ),
          border: Border.all(color: c.border),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [_dot(0), _dot(160), _dot(320)],
        ),
      ),
    );
  }

  Widget _dot(int delay) {
    final c = context.colors;
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 3),
      child: TweenAnimationBuilder<double>(
        tween: Tween(begin: 0.25, end: 1.0),
        duration: Duration(milliseconds: 500 + delay),
        builder: (_, v, child) => Opacity(opacity: v, child: child),
        child: Container(
          width: 7, height: 7,
          decoration: BoxDecoration(
              color: c.primary, shape: BoxShape.circle),
        ),
      ),
    );
  }

  // ── Input bar ────────────────────────────────────────────────────────────────
  Widget _buildInput() {
    final c = context.colors;
    return Container(
      padding: EdgeInsets.fromLTRB(
        16, 10, 16,
        MediaQuery.of(context).padding.bottom + 10,
      ),
      decoration: BoxDecoration(
        color: c.surface,
        border: Border(top: BorderSide(color: c.border)),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.05),
            blurRadius: 12,
            offset: const Offset(0, -3),
          ),
        ],
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.end,
        children: [
          Expanded(
            child: Container(
              constraints: const BoxConstraints(maxHeight: 120),
              decoration: BoxDecoration(
                color: c.surface2,
                borderRadius: BorderRadius.circular(22),
                border: Border.all(color: c.borderMd),
              ),
              child: TextField(
                controller: _ctrl,
                maxLines: 5,
                minLines: 1,
                style: TextStyle(fontSize: 14, color: c.t1, height: 1.4),
                textInputAction: TextInputAction.newline,
                decoration: InputDecoration(
                  hintText: 'Опишите проблему...',
                  hintStyle: TextStyle(color: c.t3, fontSize: 14),
                  border: InputBorder.none,
                  enabledBorder: InputBorder.none,
                  focusedBorder: InputBorder.none,
                  filled: false,
                  contentPadding:
                      const EdgeInsets.symmetric(horizontal: 16, vertical: 11),
                ),
                onSubmitted: (_) => _send(),
              ),
            ),
          ),
          const SizedBox(width: 10),
          AnimatedScale(
            scale: _hasText ? 1.0 : 0.0,
            duration: const Duration(milliseconds: 180),
            curve: Curves.easeOut,
            child: GestureDetector(
              onTap: _sending ? null : () => _send(),
              child: Container(
                width: 42, height: 42,
                decoration: BoxDecoration(
                  gradient: _sending
                      ? null
                      : LinearGradient(
                          begin: Alignment.topLeft,
                          end: Alignment.bottomRight,
                          colors: [c.primary, c.primaryDk],
                        ),
                  color: _sending ? c.surface3 : null,
                  shape: BoxShape.circle,
                ),
                child: _sending
                    ? Padding(
                        padding: const EdgeInsets.all(11),
                        child: CircularProgressIndicator(
                            strokeWidth: 2, color: c.primary),
                      )
                    : const Icon(Icons.arrow_upward_rounded,
                        color: Colors.white, size: 20),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
