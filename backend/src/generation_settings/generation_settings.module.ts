import { Module } from '@nestjs/common';
import { GenerationSettingsService } from './generation_settings.service';
import { GenerationSettingsController } from './generation_settings.controller';
import { TypeOrmModule } from '@nestjs/typeorm';
import { GenerationSetting } from './entities/generation_setting.entity';
@Module({
  imports: [TypeOrmModule.forFeature([GenerationSetting])],
  controllers: [GenerationSettingsController],
  providers: [GenerationSettingsService],
})
export class GenerationSettingsModule {}
