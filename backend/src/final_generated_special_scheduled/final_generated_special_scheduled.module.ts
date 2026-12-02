import { Module } from '@nestjs/common';
import { FinalGeneratedSpecialScheduledService } from './final_generated_special_scheduled.service';
import { FinalGeneratedSpecialScheduledController } from './final_generated_special_scheduled.controller';
import { TypeOrmModule } from '@nestjs/typeorm';
import { FinalGeneratedSpecialScheduled } from './entities/final_generated_special_scheduled.entity';
@Module({
  imports: [TypeOrmModule.forFeature([FinalGeneratedSpecialScheduled])],
  controllers: [FinalGeneratedSpecialScheduledController],
  providers: [FinalGeneratedSpecialScheduledService],
})
export class FinalGeneratedSpecialScheduledModule {}
