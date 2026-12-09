# Reference patterns

Complete, project-accurate shapes for what the `auth` slice does not show. Names are illustrative (`Item`); keep the structure. The form pattern is `lib/features/auth/application/sign_in/`.

## Loading status

One enum for a screen that loads or submits, kept in the feature's `application/`:

```dart
/// Lifecycle of a screen that loads or submits something.
enum ViewStatus { initial, loading, ready, failure }
```

## List with search and filter

State holds the loaded `items` plus the `query` and `filter`; the visible list is a **getter**, so searching never refetches. Events are a sealed class; handlers are small.

```dart
final class ItemListState extends Equatable {
  const ItemListState({
    this.status = ViewStatus.initial,
    this.items = const [],
    this.query = '',
    this.errorMessage,
  });

  final ViewStatus status;
  final List<Item> items;
  final String query;
  final String? errorMessage;

  /// [items] narrowed by [query], ignoring case and accents.
  List<Item> get visible {
    final q = normalizeForSearch(query); // lib/core/utils/search.dart
    return [for (final i in items) if (q.isEmpty || normalizeForSearch(i.title).contains(q)) i];
  }

  ItemListState copyWith({
    ViewStatus? status,
    List<Item>? items,
    String? query,
    String? Function()? errorMessage, // a closure so null can be set on purpose
  }) => ItemListState(
    status: status ?? this.status,
    items: items ?? this.items,
    query: query ?? this.query,
    errorMessage: errorMessage == null ? this.errorMessage : errorMessage(),
  );

  @override
  List<Object?> get props => [status, items, query, errorMessage];
}

class ItemListBloc extends Bloc<ItemListEvent, ItemListState> {
  ItemListBloc(this._getItems) : super(const ItemListState()) {
    on<ItemListStarted>(_onStarted);
    on<ItemQueryChanged>((e, emit) => emit(state.copyWith(query: e.query)));
  }

  final GetItems _getItems; // a UseCase<List<Item>, NoParams>

  Future<void> _onStarted(ItemListStarted event, Emitter<ItemListState> emit) async {
    emit(state.copyWith(status: ViewStatus.loading, errorMessage: () => null));
    final result = await _getItems(const NoParams());
    emit(switch (result) {
      Success(:final value) => state.copyWith(status: ViewStatus.ready, items: value),
      ResultFailure(:final failure) =>
        state.copyWith(status: ViewStatus.failure, errorMessage: () => failure.message),
    });
  }
}
```

The page renders by `status`: `loading` → a skeleton or spinner, `failure` → an error view with a retry that adds `ItemListStarted`, `ready` with an empty `visible` → an empty view. Search as you type needs a transformer: see **flutter-concurrency** (`debounceRestartable` in `lib/core/bloc/event_transformers.dart`).

## Detail by id

The id travels in the path; the route creates the bloc and fires the first event:

```dart
GoRoute(
  path: ':id',                       // nested under the list route
  builder: (context, state) => BlocProvider(
    create: (_) => sl<ItemDetailBloc>()
      ..add(ItemDetailRequested(state.pathParameters['id']!)),
    child: const ItemDetailPage(),
  ),
),
```

Add a helper to `AppRoutes` for the path (`static String item(String id) => '$list/$id';`) and navigate with `context.push(AppRoutes.item(id))`, handed to the page as a callback (`onOpen: (id) => …`), never a `context.go` inside the page. A non-null `!` on a path parameter is acceptable here because the route only matches with it (see **dart-null-safety**).

## Screen-local UI state is still a Bloc

"Which tab or chip is selected" is a Bloc too (rule 2), kept small and registered as a factory:

```dart
final class OptionSelected extends Equatable {
  const OptionSelected(this.key, this.index);
  final String key;
  final int index;
  @override
  List<Object?> get props => [key, index];
}

final class SelectionState extends Equatable {
  const SelectionState([this.selections = const {}]);
  final Map<String, int> selections;
  int of(String key, {int fallback = 0}) => selections[key] ?? fallback;
  @override
  List<Object?> get props => [selections];
}

class SelectionBloc extends Bloc<OptionSelected, SelectionState> {
  SelectionBloc() : super(const SelectionState()) {
    on<OptionSelected>(
      (e, emit) => emit(SelectionState({...state.selections, e.key: e.index})),
    );
  }
}
```

```dart
sl.registerFactory(SelectionBloc.new);   // in register<Feature>Feature
```

## Registering and routing a new feature

1. `register<Feature>Feature(GetIt sl)` in `<feature>_feature.dart`: repository (interface type) → usecases (`registerLazySingleton`) → Blocs (`registerFactory`). Same order as `lib/features/auth/auth_feature.dart`.
2. Call it from `setupDependencies` in `lib/core/di/injection_container.dart`.
3. Add the path to `lib/app/navigation/app_routes.dart` and a `GoRoute` in `app_router.dart`; a public route also goes in `AppRoutes.public`.
4. Tests under `test/features/<feature>/` mirroring `lib/`.
