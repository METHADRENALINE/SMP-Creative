package ac.grim.grimac.shaded.incendo.cloud.bukkit.internal;

import ac.grim.grimac.shaded.geantyref.TypeToken;
import ac.grim.grimac.shaded.incendo.cloud.brigadier.CloudBrigadierManager;
import ac.grim.grimac.shaded.incendo.cloud.bukkit.parser.*;
import ac.grim.grimac.shaded.incendo.cloud.bukkit.parser.location.*;
import ac.grim.grimac.shaded.incendo.cloud.bukkit.parser.selector.*;
import ac.grim.grimac.shaded.incendo.cloud.parser.ArgumentParser;
import ac.grim.grimac.shaded.incendo.cloud.parser.standard.UUIDParser;
import com.mojang.brigadier.arguments.ArgumentType;
import io.papermc.paper.command.brigadier.argument.ArgumentTypes;
import io.papermc.paper.registry.RegistryKey;
import java.util.function.Supplier;
import java.util.logging.Logger;

public final class BukkitBrigadierMapper<C> {
    private final CloudBrigadierManager<C, ?> manager;

    public BukkitBrigadierMapper(Logger logger, CloudBrigadierManager<C, ?> manager) {
        this.manager = manager;
    }

    private <T extends ArgumentParser<C, ?>> void map(TypeToken<T> token, Supplier<ArgumentType<?>> factory) {
        manager.registerMapping(token, b -> b.to(parser -> factory.get()));
    }

    public void registerBuiltInMappings() {
        map(new TypeToken<UUIDParser<C>>() {}, ArgumentTypes::uuid);
        map(new TypeToken<NamespacedKeyParser<C>>() {}, ArgumentTypes::namespacedKey);
        map(new TypeToken<EnchantmentParser<C>>() {}, () -> ArgumentTypes.resourceKey(RegistryKey.ENCHANTMENT));
        map(new TypeToken<ItemStackParser<C>>() {}, ArgumentTypes::itemStack);
        map(new TypeToken<ItemStackPredicateParser<C>>() {}, ArgumentTypes::itemPredicate);
        map(new TypeToken<BlockPredicateParser<C>>() {}, ArgumentTypes::blockInWorldPredicate);
        map(new TypeToken<SingleEntitySelectorParser<C>>() {}, ArgumentTypes::entity);
        map(new TypeToken<SinglePlayerSelectorParser<C>>() {}, ArgumentTypes::player);
        map(new TypeToken<MultipleEntitySelectorParser<C>>() {}, ArgumentTypes::entities);
        map(new TypeToken<MultiplePlayerSelectorParser<C>>() {}, ArgumentTypes::players);
        map(new TypeToken<LocationParser<C>>() {}, ArgumentTypes::finePosition);
        map(new TypeToken<Location2DParser<C>>() {}, ArgumentTypes::columnFinePosition);
    }

    public <T extends ArgumentParser<C, ?>> void mapSimpleNMS(TypeToken<T> token, String name, boolean suggest) {
        if (!"resource_location".equals(name)) throw new IllegalArgumentException(name);
        manager.registerMapping(token, b -> {
            b.to(parser -> ArgumentTypes.namespacedKey());
            if (suggest) b.cloudSuggestions();
        });
    }
}
