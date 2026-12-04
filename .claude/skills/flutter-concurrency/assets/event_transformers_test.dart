import 'dart:async';

import 'package:bloc_test/bloc_test.dart';
import 'package:flutter_app_template/core/bloc/event_transformers.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:flutter_test/flutter_test.dart';

class Q {
  Q(this.text, this.reply);
  final String text;
  final Completer<String> reply;
}

class B extends Bloc<Q, List<String>> {
  B([EventTransformer<Q>? t]) : super(const []) {
    on<Q>((e, emit) async {
      emit([...state, 'loading ${e.text}']);
      final r = await e.reply.future;
      emit([...state, r]);
    }, transformer: t);
  }
}

class Tick {}

class D extends Bloc<Tick, int> {
  D(this.gate) : super(0) {
    on<Tick>((e, emit) async {
      await gate.future;
      emit(state + 1);
    }, transformer: droppable());
  }
  final Completer<void> gate;
}

void main() {
  test('restartable drops the stale reply that arrives last', () async {
    final b = B(restartable());
    final a = Q('a', Completer()), c = Q('ab', Completer());
    b.add(a);
    await Future<void>.delayed(Duration.zero);
    b.add(c);
    await Future<void>.delayed(Duration.zero);
    c.reply.complete('ab done');
    await Future<void>.delayed(Duration.zero);
    a.reply.complete('a done');
    await Future<void>.delayed(Duration.zero);
    expect(b.state, ['loading a', 'loading ab', 'ab done']);
    await b.close();
  });

  test('the default (concurrent) lets the stale reply land last', () async {
    final b = B();
    final a = Q('a', Completer()), c = Q('ab', Completer());
    b.add(a);
    await Future<void>.delayed(Duration.zero);
    b.add(c);
    await Future<void>.delayed(Duration.zero);
    c.reply.complete('ab done');
    await Future<void>.delayed(Duration.zero);
    a.reply.complete('a done');
    await Future<void>.delayed(Duration.zero);
    expect(b.state.last, 'a done');
    await b.close();
  });

  blocTest<B, List<String>>(
    'debounceRestartable handles only the last keystroke',
    build: () => B(debounceRestartable(const Duration(milliseconds: 300))),
    act: (b) {
      b.add(Q('a', Completer()..complete('a done')));
      b.add(Q('ab', Completer()..complete('ab done')));
    },
    wait: const Duration(milliseconds: 350),
    expect: () => [
      ['loading ab'],
      ['loading ab', 'ab done'],
    ],
  );

  test('droppable ignores ticks while one is in flight', () async {
    final gate = Completer<void>();
    final d = D(gate);
    d
      ..add(Tick())
      ..add(Tick())
      ..add(Tick());
    await Future<void>.delayed(Duration.zero);
    gate.complete();
    await Future<void>.delayed(Duration.zero);
    expect(d.state, 1);
    d.add(Tick());
    await Future<void>.delayed(Duration.zero);
    expect(d.state, 2);
    await d.close();
  });
}
